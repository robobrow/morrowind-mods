-- Kado override of FloraAndFauna MWSE (Syanide)
-- Upstream bug: simulate runs every frame and spam-teleports NPCs when player has no LOS
-- (e.g. standing in Seyda Neen). That + MODL base_animKnA on picks-many-flower CTDs in
-- AnimationAttachment::SetLayerKeyframes / SneakRight1h.
-- Fix: skip teleport if already in destination; throttle schedule to ~2s.

local configFileName = "FloraAndFauna"
local configDefaults = {
    moveLumma = 0,
    lummaMovedDay = nil
}
local config = mwse.loadConfig(configFileName, configDefaults)

local moveLumma = config.moveLumma
local lummaMovedDay = config.lummaMovedDay

local function saveConfig()
    config.moveLumma = moveLumma
    config.lummaMovedDay = lummaMovedDay
    mwse.saveConfig(configFileName, config)
end

local function cellMatches(ref, cellId)
    if not ref or not ref.cell then return false end
    local id = (ref.cell.id or ref.cell.name or ""):lower()
    return id == cellId:lower()
end

local function needsMove(ref, cellId, x, y, z)
    if not ref then return false end
    if not cellMatches(ref, cellId) then return true end
    local p = ref.position
    if not p then return true end
    local dx, dy, dz = p.x - x, p.y - y, p.z - z
    return (dx * dx + dy * dy + dz * dz) > (64 * 64)
end

local function moveIfNeeded(ref, cellId, x, y, z, rotZ)
    if not needsMove(ref, cellId, x, y, z) then
        return
    end
    tes3.positionCell({
        reference = ref,
        cell = cellId,
        position = { x, y, z },
        orientation = tes3vector3.new(0, 0, rotZ),
    })
end

local function nightOrBadWeather()
    local hour = tes3.getGlobal("GameHour")
    local weather = tes3.getCurrentWeather()
    local idx = weather and weather.index or 0
    return hour > 21 or hour < 6 or idx > 3
end

local function updatePicksManyFlowerState()
    local picksOutside = tes3.getReference("picks-many-flower")
    if not picksOutside then return end

    local hasLOS = tes3.testLineOfSight({
        reference1 = tes3.player,
        reference2 = picksOutside,
    })
    if hasLOS then return end

    if nightOrBadWeather() then
        moveIfNeeded(picksOutside, "Pelagiad, Hillflower Manor", -167, 545, -137, 180)
    else
        moveIfNeeded(picksOutside, "Pelagiad", 4512, -60417, 692, 120)
    end
end

local function updateManaibaState()
    local manaiba = tes3.getReference("manaiba yanumibaal")
    if not manaiba then return end

    local hasLOS = tes3.testLineOfSight({
        reference1 = tes3.player,
        reference2 = manaiba,
    })
    if hasLOS then return end

    if nightOrBadWeather() then
        moveIfNeeded(manaiba, "Zainab Camp, Manaiba Yanumibaal's Yurt", 103, 122, -78, 280)
    else
        moveIfNeeded(manaiba, "Zainab Camp", 75968, 86233, 854, 17)
    end
end

local function updatelummalexiusState()
    local lummalexius = tes3.getReference("lumma lexius")
    if not lummalexius then return end
    if moveLumma ~= 1 then return end

    local hasLOS = tes3.testLineOfSight({
        reference1 = tes3.player,
        reference2 = lummalexius,
    })
    if hasLOS then return end

    if nightOrBadWeather() then
        moveIfNeeded(lummalexius, "Zainab Camp, Manaiba Yanumibaal's Yurt", 113, 251, -78, 240)
    else
        moveIfNeeded(lummalexius, "Zainab Camp", 75960, 86364, 866, 315)
    end
end

local function moveLummaToZainab()
    local player = tes3.player
    local FF_Natives = tes3.getJournalIndex({ id = "FF_Natives" })
    local Lumma = tes3.getReference("lumma lexius")
    if not Lumma then return end

    if Lumma.cell == player.cell and FF_Natives == 50 then
        if moveLumma == 1 then
            mwse.log("Lumma has already moved, skipping.")
        else
            tes3.fadeTo({})
            timer.start({
                duration = 1.0,
                callback = function()
                    tes3.positionCell({
                        reference = Lumma,
                        cell = "Zainab Camp",
                        position = {75960, 86364, 866},
                        orientation = tes3vector3.new(0, 0, 315),
                    })
                    tes3.setAIWander({
                        reference = Lumma,
                        idles = {60, 20, 10, 10, 0, 0, 0, 0},
                        range = 0,
                        duration = 5,
                        time = 0,
                    })
                    tes3.fadeIn({})
                end,
            })
            moveLumma = 1
            lummaMovedDay = tes3.getGlobal("daysPassed")
            mwse.log("Lumma moved to Zainab Camp on day " .. lummaMovedDay)
            saveConfig()
        end
    end
end

local function moveLummaBack()
    local player = tes3.player
    local Lumma = tes3.getReference("lumma lexius")
    if not Lumma then return end
    if Lumma.cell == player.cell then
        return
    elseif player.cell and player.cell.id == "Pelagiad, Hillflower Manor" then
        tes3.fadeTo({})
        timer.start({
            duration = 1.0,
            callback = function()
                tes3.positionCell({
                    reference = Lumma,
                    cell = "Pelagiad, Hillflower Manor",
                    position = {-38, 308, -135},
                    orientation = tes3vector3.new(0, 0, 315),
                })
                tes3.setAIWander({
                    reference = Lumma,
                    idles = {60, 20, 10, 10, 0, 0, 0, 0},
                    range = 256,
                    duration = 5,
                    time = 0,
                })
                tes3.fadeIn({})
            end,
        })
        tes3.setJournalIndex({ id = "FF_Natives", index = 55 })
        tes3.messageBox({ message = "I should return to Pelagiad and speak with Lumma Lexius." })
        lummaMovedDay = nil
        moveLumma = 0
        mwse.log("Lumma returned.")
        saveConfig()
    else
        timer.start({
            duration = 1.0,
            callback = function()
                tes3.positionCell({
                    reference = Lumma,
                    cell = "Pelagiad, Hillflower Manor",
                    position = {-38, 308, -135},
                    orientation = tes3vector3.new(0, 0, 315),
                })
                tes3.setAIWander({
                    reference = Lumma,
                    idles = {60, 20, 10, 10, 0, 0, 0, 0},
                    range = 256,
                    duration = 5,
                    time = 0,
                })
            end,
        })
        tes3.setJournalIndex({ id = "FF_Natives", index = 55 })
        tes3.messageBox({ message = "I should return to Pelagiad and speak with Lumma Lexius." })
        lummaMovedDay = nil
        moveLumma = 0
        mwse.log("Lumma returned.")
        saveConfig()
    end
end

local accum = 0
local INTERVAL = 2.0

event.register("simulate", function(e)
    accum = accum + (e.delta or 0)
    if accum < INTERVAL then return end
    accum = 0

    updatePicksManyFlowerState()
    updateManaibaState()
    updatelummalexiusState()
    moveLummaToZainab()
    if moveLumma == 1 and lummaMovedDay then
        local currentDay = tes3.getGlobal("daysPassed")
        if currentDay - lummaMovedDay >= 14 then
            moveLummaBack()
        end
    end
end)

mwse.log("[Kado Flora Fauna Anim Fix] Overrode Syanide/FloraAndFauna (throttle + skip redundant teleports)")
