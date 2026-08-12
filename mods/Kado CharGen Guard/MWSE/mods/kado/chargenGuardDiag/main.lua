--[[
  Kado CharGen Guard — Gravius freeze diagnostics
  Logs Activate / MenuDialog begin+end / infoResponse so we can tell
  Lua-hook hang vs native hang after MenuDialog.
]]

local function isCaptain(ref)
    if not ref or not ref.baseObject then return false end
    local id = (ref.baseObject.id or ""):lower()
    if id == "chargen captain" then return true end
    local name = (ref.object and ref.object.name or ""):lower()
    return name == "sellus gravius"
end

local function chargenState()
    return tes3.getGlobal("CharGenState")
end

local function captLabel(ref)
    return ref and ref.baseObject and ref.baseObject.id or "?"
end

event.register("activate", function(e)
    if e.activator ~= tes3.player then return end
    if not isCaptain(e.target) then return end
    mwse.log("[Kado CharGen Guard DIAG] ACTIVATE capt=%s CharGenState=%s",
        captLabel(e.target), tostring(chargenState()))
end)

-- High priority = runs before most MenuDialog hooks
event.register("uiActivated", function(e)
    if not e.newlyCreated then return end
    local actor = e.element:getPropertyObject("PartHyperText_actor")
    local ref = actor and actor.reference
    if not isCaptain(ref) then return end
    mwse.log("[Kado CharGen Guard DIAG] MenuDialog BEGIN capt=%s CharGenState=%s",
        captLabel(ref), tostring(chargenState()))
end, { filter = "MenuDialog", priority = 10000 })

-- Low priority = runs after most MenuDialog hooks
event.register("uiActivated", function(e)
    if not e.newlyCreated then return end
    local actor = e.element:getPropertyObject("PartHyperText_actor")
    local ref = actor and actor.reference
    if not isCaptain(ref) then return end
    mwse.log("[Kado CharGen Guard DIAG] MenuDialog END (all uiActivated hooks finished) capt=%s",
        captLabel(ref))
end, { filter = "MenuDialog", priority = -10000 })

event.register("infoResponse", function(e)
    local ref = e.reference
    if not ref then
        local menu = tes3ui.findMenu("MenuDialog")
        if menu then
            local mob = menu:getPropertyObject("PartHyperText_actor")
            ref = mob and mob.reference
        end
    end
    if not isCaptain(ref) then return end
    mwse.log("[Kado CharGen Guard DIAG] infoResponse cmd=%s info=%s",
        e.command and "set" or "NIL", e.info and e.info.id or "?")
end)

event.register("infoGetText", function(e)
    local ref = e.reference
    if not ref then
        local menu = tes3ui.findMenu("MenuDialog")
        if menu then
            local mob = menu:getPropertyObject("PartHyperText_actor")
            ref = mob and mob.reference
        end
    end
    if not isCaptain(ref) then return end
    mwse.log("[Kado CharGen Guard DIAG] infoGetText info=%s", e.info and e.info.id or "?")
end)

event.register("loaded", function()
    mwse.log("[Kado CharGen Guard DIAG] loaded (BEGIN/END MenuDialog tracers on)")
end)
