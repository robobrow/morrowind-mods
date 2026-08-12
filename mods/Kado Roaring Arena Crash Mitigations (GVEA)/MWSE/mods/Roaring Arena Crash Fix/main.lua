--[[
    Mod: Roaring Arena Crash Fix
    Author: Community patch (for Roaring Arena by GrumblingVomit, Von Djangos)
    Version: 1.1
    Description: Fixes creature cleanup when leaving Vivec Arena mid-fight (teleport crash).
    Also fixes stuck fights: dead fighter + winner not leaving between rounds.
    Patches: Roaring Arena - Betting and Bloodletting (Nexus 50954)
]]--

local modName = "Roaring Arena Crash Fix"
local DEATH_CLEANUP_DELAY = 10 -- seconds of game time after a death before cleanup

--- Check if a cell is part of the Vivec Arena combat area.
--- Arena exterior = grid 4,-11; also check Arena Pit/Waistworks (interiors).
local function isArenaCell(cell)
    if not cell then return false end
    if cell.isInterior then
        local name = cell.name or cell.editorName or ""
        return name:lower():find("arena") ~= nil and name:lower():find("vivec") ~= nil
    else
        return cell.gridX == 4 and cell.gridY == -11
    end
end

--- Check if a reference is a GVEA arena combat creature (T1 or T2).
local function isArenaCreature(ref)
    if not ref or not ref.object then return false end
    local id = ref.object.id or ""
    return id:match("^GVEA_T1_") or id:match("^GVEA_T2_")
end

--- Check if a reference is a GVEA arena combatant (creature or NPC fighter).
local function isArenaCombatant(ref)
    if not ref or not ref.object then return false end
    local id = ref.object.id or ""
    return id:match("^GVEA_T1_") or id:match("^GVEA_T2_")
end

--- Check if a reference is a GVEA spectator (prone to scene-graph corruption).
local function isArenaSpectator(ref)
    if not ref or not ref.object then return false end
    local id = ref.object.id or ""
    return id:match("^GVEA_Spc") or id:match("^GVEA_Nevrasa")
end

local function onCellChanged(e)
    local prev = e.previousCell
    if not prev then return end -- Loading game; nothing to clean

    if not isArenaCell(prev) then return end

    -- Player left Arena. Force cleanup so creatures don't persist with invalid scene graphs.
    local gveaForceClean = tes3.findGlobal("GVEA_ForceClean")
    if gveaForceClean then
        gveaForceClean.value = 1
    end

    -- Aggressive cleanup: disable and delete arena creatures in the cell we left.
    -- Prevents NiNode crash when loading another cell (e.g. Balmora) if refs persist.
    local ok, err = pcall(function()
        for ref in prev:iterateReferences({ tes3.objectType.creature }, true) do
            if isArenaCreature(ref) and not ref.disabled and not ref.deleted then
                ref:disable()
                ref:delete()
            end
        end
    end)
    if not ok then
        mwse.log("[%s] Creature cleanup warning: %s", modName, tostring(err))
    end

    -- Disable spectator refs when leaving to prevent "No scene graph" / animation errors
    -- during cell unload. They reload fresh when we return.
    ok, err = pcall(function()
        for ref in prev:iterateReferences({ tes3.objectType.npc }, true) do
            if isArenaSpectator(ref) and not ref.disabled then
                ref:disable()
            end
        end
    end)
    if not ok then
        mwse.log("[%s] Spectator cleanup warning: %s", modName, tostring(err))
    end
end

--- Run 10 seconds after an Arena combatant death. Cleans dead refs and winner if fight is over.
local function runDelayedBetweenRoundsCleanup()
    local cell = tes3.player and tes3.player.cell
    if not cell or not isArenaCell(cell) then return end -- Player left; cellChanged already handled

    local toDelete, deadCount, livingCount = {}, 0, 0
    local ok, err = pcall(function()
        for ref in cell:iterateReferences({ tes3.objectType.creature, tes3.objectType.npc }, true) do
            if not isArenaCombatant(ref) then goto continue end
            if ref.disabled or ref.deleted then goto continue end

            if ref.isDead == true then
                deadCount = deadCount + 1
                toDelete[#toDelete + 1] = ref
            else
                livingCount = livingCount + 1
            end
            ::continue::
        end
    end)
    if not ok then
        mwse.log("[%s] Between-rounds cleanup warning: %s", modName, tostring(err))
        return
    end

    for _, ref in ipairs(toDelete) do
        pcall(function() ref:disable(); ref:delete() end)
    end

    -- If we found dead refs and at most one living (winner), set ForceClean and clean winner
    if deadCount > 0 and livingCount <= 1 then
        local gveaForceClean = tes3.findGlobal("GVEA_ForceClean")
        if gveaForceClean then
            gveaForceClean.value = 1
        end
        if livingCount == 1 then
            pcall(function()
                for ref in cell:iterateReferences({ tes3.objectType.creature, tes3.objectType.npc }, true) do
                    if isArenaCombatant(ref) and not ref.disabled and not ref.deleted then
                        ref:disable()
                        ref:delete()
                        break
                    end
                end
            end)
        end
    end
end

local function onDeath(e)
    if not e.reference or not isArenaCombatant(e.reference) then return end
    local cell = e.reference.cell
    if not cell or not isArenaCell(cell) then return end

    timer.start{
        type = timer.simulate,
        duration = DEATH_CLEANUP_DELAY,
        callback = runDelayedBetweenRoundsCleanup,
        persist = false,
    }
end

event.register(tes3.event.initialized, function()
    event.register(tes3.event.cellChanged, onCellChanged)
    event.register(tes3.event.death, onDeath)
    mwse.log("[%s] Loaded - Arena cleanup on leave + %.0fs after death enabled", modName, DEATH_CLEANUP_DELAY)
end)
