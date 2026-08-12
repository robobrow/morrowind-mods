--[[
  Kado Bardic + Entertainers Stage Fork
  - Adds topic "stage a performance" for innkeepers
  - Hides Bardic/EE performance topics until player picks a path (stops Choice loops)
  - Choice 200/201/202 live in the ESP (outside EE 0-90 / Bardic 1-4)

  Critical: never allow the fork / performance topics on non-innkeepers,
  including during CharGen (Gravius). Skipping filters in CharGen left the
  unfiltered ESP Choice offer live on Gravius = dialogue softlock (no goodbye).
]]

local TOPIC_STAGE = "stage a performance"
local TOPIC_BARDIC = "give a performance"
local TOPIC_EE = "entertain the patrons"

local INFO = {
    offer = "9001707209990000200",
    bard = "9001707209990000201",
    ee = "9001707209990000202",
    bye = "9001707209990000203",
}

local OUR_INFO = {
    [INFO.offer] = true,
    [INFO.bard] = true,
    [INFO.ee] = true,
    [INFO.bye] = true,
}

local OUR_TOPICS = {
    [TOPIC_STAGE] = true,
    [TOPIC_BARDIC] = true,
    [TOPIC_EE] = true,
}

local PUBLICAN_CLASSES = {
    publican = true,
    t_sky_publican = true,
    t_cyr_publican = true,
    t_glb_publican = true,
}

local GUI_ID_MenuDialog = tes3ui.registerID("MenuDialog")
local GUI_ID_MenuDialog_a_topic = tes3ui.registerID("MenuDialog_a_topic")
local GUI_ID_MenuDialog_topics_pane = tes3ui.registerID("MenuDialog_topics_pane")
local GUI_ID_PartScrollPane_pane = tes3ui.registerID("PartScrollPane_pane")

local function pdata()
    local d = tes3.player.data
    d.kadoBardicEE = d.kadoBardicEE or {}
    return d.kadoBardicEE
end

local function inChargen()
    local state = tes3.getGlobal("CharGenState")
    return state ~= nil and state >= 0
end

local function isInnkeeper(ref)
    if not ref or not ref.object then return false end
    local ok, common = pcall(require, "mer.bardicInspiration.common")
    if ok and common and common.isInnkeeper then
        return common.isInnkeeper(ref) == true
    end
    local class = ref.object.class
    if class and PUBLICAN_CLASSES[class.id:lower()] then
        return true
    end
    return false
end

--- Performance dialogue only for real innkeepers, never during CharGen.
local function allowPerformanceDialog(ref)
    if inChargen() then return false end
    return isInnkeeper(ref)
end

local function dialogRef()
    local menu = tes3ui.findMenu(GUI_ID_MenuDialog)
    if not menu then return nil end
    local mob = menu:getPropertyObject("PartHyperText_actor")
    if mob and mob.reference then return mob.reference end
    if tes3ui.getServiceActor then
        mob = tes3ui.getServiceActor()
        if mob and mob.reference then return mob.reference end
    end
    return nil
end

local function clearRoute()
    local d = pdata()
    d.route = nil
    d.npcId = nil
end

local function setRoute(route, ref)
    if not allowPerformanceDialog(ref) then
        clearRoute()
        return
    end
    local d = pdata()
    d.route = route -- "bardic" | "ee"
    d.npcId = ref and ref.baseObject.id:lower() or nil
end

local function routeFor(ref)
    local d = pdata()
    if not d.route or not ref then return nil end
    if d.npcId and ref.baseObject.id:lower() ~= d.npcId then
        return nil
    end
    return d.route
end

--- Strip performance topics from the topic list so they cannot softlock dialogue.
local function hidePerformanceTopics(menu)
    if not menu then return end
    local ref = dialogRef()
    if allowPerformanceDialog(ref) then return end

    local topicsRoot = menu:findChild(GUI_ID_MenuDialog_topics_pane)
    if not topicsRoot then return end
    local topicsPane = topicsRoot:findChild(GUI_ID_PartScrollPane_pane) or topicsRoot
    local changed = false
    for _, element in ipairs(topicsPane.children) do
        if element.id == GUI_ID_MenuDialog_a_topic then
            local dialogue = element:getPropertyObject("PartHyperText_dialog")
            local id = dialogue and dialogue.id and dialogue.id:lower() or nil
            if id and OUR_TOPICS[id] then
                if element.visible then
                    element.visible = false
                    changed = true
                end
            end
        end
    end
    if changed then
        menu:updateLayout()
    end
end

local function onLoaded()
    -- Still learn the topic (Bardic does the same), but MenuDialog + infoFilter
    -- keep it off Gravius / CharGen / non-innkeepers.
    tes3.addTopic{ topic = TOPIC_STAGE }
    mwse.log("[Kado Bardic Entertainers Interop] loaded (CharGen-safe topic gate)")
end
event.register("loaded", onLoaded)

-- Different NPC: reset path so fork is required again.
event.register("activate", function(e)
    if e.activator ~= tes3.player then return end
    if inChargen() then return end
    local d = pdata()
    if not d.route and not d.npcId then return end
    local target = e.target
    if not target or not target.baseObject then return end
    if target.baseObject.objectType ~= tes3.objectType.npc then return end
    if d.npcId and target.baseObject.id:lower() ~= d.npcId then
        clearRoute()
    end
end)

---@param e infoFilterEventData
local function onInfoFilter(e)
    if not e.dialogue or not e.info then return end

    local dial = (e.dialogue.id or ""):lower()
    local infoId = e.info.id

    -- Stay off every other dialogue graph.
    if not OUR_TOPICS[dial] and not OUR_INFO[infoId] then
        return
    end

    local ref = e.reference or dialogRef()

    -- CharGen + non-innkeepers: kill fork / performance infos entirely.
    -- (Filtering alone is not enough if the topic is clicked — also hide in UI.)
    if not allowPerformanceDialog(ref) then
        e.passes = false
        return
    end

    local route = routeFor(ref)

    if dial == TOPIC_STAGE then
        return
    end

    if dial == TOPIC_BARDIC then
        if route ~= "bardic" then
            e.passes = false
        end
        return
    end

    if dial == TOPIC_EE then
        if route ~= "ee" then
            e.passes = false
        end
        return
    end
end
event.register("infoFilter", onInfoFilter)

local function onInfoGetText(e)
    if not e.info then return end
    local id = e.info.id
    if not OUR_INFO[id] then return end
    local ref = e.reference or dialogRef()
    if id == INFO.bard then
        setRoute("bardic", ref)
    elseif id == INFO.ee then
        setRoute("ee", ref)
    elseif id == INFO.bye then
        clearRoute()
    end
end
event.register("infoGetText", onInfoGetText)

-- Hide topics whenever MenuDialog appears or refreshes.
-- Skip entirely during CharGen / Gravius (no UI churn on ForceGreeting).
event.register("uiActivated", function(e)
    if not e.newlyCreated then return end
    if inChargen() then return end
    local menu = e.element
    local ref = dialogRef()
    if ref then
        local id = (ref.baseObject and ref.baseObject.id or ""):lower()
        local name = (ref.object.name or ""):lower()
        if id == "chargen captain" or name == "sellus gravius" then
            return
        end
    end
    hidePerformanceTopics(menu)
    -- Re-hide after topic list rebuilds (greeting / hyperlink clicks).
    menu:registerAfter("update", function()
        hidePerformanceTopics(menu)
    end)
end, { filter = "MenuDialog" })
