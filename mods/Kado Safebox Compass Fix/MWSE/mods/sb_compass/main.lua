local interop = require("sb_compass.interop")
interop.mcm.init()

local hudCustomiser = include("seph.hudCustomizer.interop")

local signs = { "furn_com_fence_01", "furn_com_fence_02", "furn_com_fence_03" }

local function has_value(tab, val)
    if (val ~= nil) then
        for _, value in ipairs(tab) do
            if value == val then
                return true
            end
        end
    end
    return false
end

local function string_starts(String, Start)
    return string.sub(String, 1, string.len(Start)) == Start
end

--- Drop marker UI for refs MWSE already invalidated (objectInvalidated stale pointer).
local function purgeInvalidMarkers()
    local dead = {}
    for ref, _ in pairs(interop.mcm.uiMarkers) do
        if not ref:isValid() then
            dead[#dead + 1] = ref
        end
    end
    for _, ref in ipairs(dead) do
        local markerData = interop.mcm.uiMarkers[ref]
        interop.mcm.uiMarkers[ref] = nil
        for _, category in pairs(interop.mcm.distMarkers) do
            table.removevalue(category, ref)
        end
        if markerData then
            pcall(function()
                if markerData.marker then markerData.marker:destroy() end
            end)
            pcall(function()
                if markerData.mini then markerData.mini:destroy() end
            end)
            pcall(function()
                if type(markerData.sub) == "userdata" then markerData.sub:destroy() end
            end)
        end
    end
end

local function referenceActivatedCallback(e)
    if (interop.isCompassEnabled()) then
        local ref = e.reference
        if not ref or not ref:isValid() then
            return
        end
        local type = ref.baseObject.objectType
        if (interop.mcm.config.mrkSign.enabled and has_value(signs, ref.baseObject.id)) then
            table.insert(interop.mcm.distMarkers.mid, ref)
            interop.registerMarker(ref, tostring(ref), "Icons\\sb_compass\\directions.tga", interop.mcm.config.mrkBanner.colour)
        elseif (interop.mcm.config.mrkTransport.enabled and string_starts(ref.baseObject.id, "active_port_")) then
            table.insert(interop.mcm.distMarkers.mid, ref)
            interop.registerMarker(ref, tostring(ref), "Icons\\sb_compass\\propylon.tga", interop.mcm.config.mrkTransport.colour)
        elseif (interop.mcm.config.mrkBanner.enabled and type == tes3.objectType.activator and ref.baseObject.script and (ref.baseObject.script.id == "OutsideBanner" or ref.baseObject.script.id == "SignRotate") and ref.name ~= "") then
            table.insert(interop.mcm.distMarkers.mid, ref)
            interop.registerMarker(ref, tostring(ref), "Icons\\sb_compass\\sign.tga", interop.mcm.config.mrkSign.colour)
        elseif (type == tes3.objectType.npc) then
            if (interop.mcm.config.mrkTransport.enabled) then
                if (ref.baseObject.aiConfig.travelDestinations) then
                    table.insert(interop.mcm.distMarkers.far, ref)
                    interop.registerMarker(ref, tostring(ref), "Icons\\sb_compass\\travel.tga", interop.mcm.config.mrkTransport.colour)
                elseif (interop.mcm.config.mrkSpellsMerchant.enabled and ref.baseObject.aiConfig.merchantFlags == tes3.merchantService.spells) then
                    table.insert(interop.mcm.distMarkers.near, ref)
                    interop.registerMarker(ref, tostring(ref), "Icons\\sb_compass\\spells.tga", interop.mcm.config.mrkMerchant.colour)
                elseif (interop.mcm.config.mrkTrainMerchant.enabled and ref.baseObject.aiConfig.merchantFlags == tes3.merchantService.training) then
                    table.insert(interop.mcm.distMarkers.near, ref)
                    interop.registerMarker(ref, tostring(ref), "Icons\\sb_compass\\train.tga", interop.mcm.config.mrkMerchant.colour)
                elseif (interop.mcm.config.mrkSpellmakingMerchant.enabled and ref.baseObject.aiConfig.merchantFlags == tes3.merchantService.spellmaking) then
                    table.insert(interop.mcm.distMarkers.near, ref)
                    interop.registerMarker(ref, tostring(ref), "Icons\\sb_compass\\spellmaking.tga", interop.mcm.config.mrkMerchant.colour)
                elseif (interop.mcm.config.mrkEnchantmentMerchant.enabled and ref.baseObject.aiConfig.merchantFlags == tes3.merchantService.enchanting) then
                    table.insert(interop.mcm.distMarkers.near, ref)
                    interop.registerMarker(ref, tostring(ref), "Icons\\sb_compass\\enchantment.tga", interop.mcm.config.mrkMerchant.colour)
                elseif (interop.mcm.config.mrkRepairMerchant.enabled and ref.baseObject.aiConfig.merchantFlags == tes3.merchantService.repair) then
                    table.insert(interop.mcm.distMarkers.near, ref)
                    interop.registerMarker(ref, tostring(ref), "Icons\\sb_compass\\repair.tga", interop.mcm.config.mrkMerchant.colour)
                elseif (ref.baseObject.aiConfig.merchantFlags > 0) then
                    table.insert(interop.mcm.distMarkers.near, ref)
                    interop.registerMarker(ref, tostring(ref), "Icons\\sb_compass\\services.tga", interop.mcm.config.mrkMerchant.colour)
                end
            end
        elseif (interop.getFarSoon(ref.baseObject.id)) then
            local far = interop.getFarSoon(ref.baseObject.id)
            table.insert(interop.mcm.distMarkers.far, ref)
            interop.registerMarker(ref, tostring(ref), far[1], far[2])
        elseif (interop.getMidSoon(ref.baseObject.id)) then
            local mid = interop.getMidSoon(ref.baseObject.id)
            table.insert(interop.mcm.distMarkers.mid, ref)
            interop.registerMarker(ref, tostring(ref), mid[1], mid[2])
        elseif (interop.getNearSoon(ref.baseObject.id)) then
            local near = interop.getNearSoon(ref.baseObject.id)
            table.insert(interop.mcm.distMarkers.near, ref)
            interop.registerMarker(ref, tostring(ref), near[1], near[2])
        elseif (interop.getDynamicSoon(ref.baseObject.id)) then
            local dynamic = interop.getDynamicSoon(ref.baseObject.id)
            table.insert(interop.mcm.distMarkers.dyn, ref)
            interop.registerMarker(ref, tostring(ref), dynamic[1], dynamic[2])
        end
        for _, event in ipairs(interop.mcm.uiEvents) do
            if (event[1] == tes3.event.referenceActivated) then
                event[2](e)
            end
        end
    end
end

local function referenceDeactivatedCallback(e)
    if (interop.isCompassEnabled()) then
        local ref = e.reference
        if ref and ref:isValid() then
            interop.destroyMarker(ref)
        else
            purgeInvalidMarkers()
        end
        for _, event in ipairs(interop.mcm.uiEvents) do
            if (event[1] == tes3.event.referenceDeactivated) then
                event[2](e)
            end
        end
    end
end

local function objectInvalidatedCallback(e)
    if (interop.isCompassEnabled()) then
        local obj = e.object
        local isRef = false
        if obj then
            local ok, result = pcall(function()
                return obj:isValid() and obj.objectType == tes3.objectType.reference
            end)
            isRef = ok and result
        end
        if isRef then
            referenceDeactivatedCallback({ reference = obj })
        else
            purgeInvalidMarkers()
        end
        for _, event in ipairs(interop.mcm.uiEvents) do
            if (event[1] == tes3.event.objectInvalidated) then
                event[2](e)
            end
        end
    end
end

local function simulateCallback(e)
    local compass = interop.getCompass()
    if compass then
        compass.visible = interop.isCompassEnabled()
    end
    if (interop.isCompassEnabled()) then
        if (interop.getRefreshState() == 1) then
            interop.mcm.uiRefreshState = 2
            purgeInvalidMarkers()
            for ref, _ in pairs(interop.mcm.uiMarkers) do
                referenceDeactivatedCallback({ reference = ref })
            end
            for _, cell in ipairs(tes3.getActiveCells()) do
                for ref in cell:iterateReferences() do
                    referenceActivatedCallback({ reference = ref })
                end
            end
            interop.mcm.uiRefreshState = 0
        elseif (interop.getRefreshState() == 0) then
            for _, ref in pairs(interop.mcm.distMarkers.far) do
                if ref:isValid() and interop.getMarker(ref) then
                    interop.getMarker(ref).marker.visible = true
                    interop.updateMarkers(ref)
                end
            end
            for _, ref in pairs(interop.mcm.distMarkers.mid) do
                if ref:isValid() and interop.getMarker(ref) then
                    local dist = math.sqrt(math.abs(ref.position.x - tes3.player.position.x) ^ 2 + math.abs(ref.position.y - tes3.player.position.y) ^ 2)
                    if (dist <= 2 ^ interop.mcm.config.midDist) then
                        interop.getMarker(ref).marker.visible = true
                        interop.updateMarkers(ref)
                    else
                        interop.getMarker(ref).marker.visible = false
                        interop.getMarker(ref).mini.visible = false
                    end
                end
            end
            for _, ref in pairs(interop.mcm.distMarkers.near) do
                if ref:isValid() and interop.getMarker(ref) then
                    local dist = math.sqrt(math.abs(ref.position.x - tes3.player.position.x) ^ 2 + math.abs(ref.position.y - tes3.player.position.y) ^ 2)
                    if (dist <= 2 ^ interop.mcm.config.nearDist) then
                        interop.getMarker(ref).marker.visible = true
                        interop.updateMarkers(ref)
                    else
                        interop.getMarker(ref).marker.visible = false
                        interop.getMarker(ref).mini.visible = false
                    end
                end
            end
            for _, ref in pairs(interop.mcm.distMarkers.dyn) do
                if ref:isValid() and interop.getMarker(ref) then
                    interop.updateMarkers(ref)
                end
            end
            for _, event in ipairs(interop.mcm.uiEvents) do
                if (event[1] == tes3.event.simulate) then
                    event[2](e)
                end
            end
        end
    end
end

local function uiActivatedCallback(e)
    if (e.newlyCreated) then
        local multiMain = e.element:findChild(tes3ui.registerID("PartNonDragMenu_main"))
        interop.mcm.compass = multiMain:createRect { id = "sb_compass", color = interop.mcm.colours.black }
        interop.mcm.compass.width = tes3.worldController.viewWidth / 3
        interop.mcm.compass.height = 32 + 4
        interop.mcm.compass.absolutePosAlignX = 0.5
        interop.mcm.compass.absolutePosAlignY = 0.01
        interop.mcm.compass.alpha = 0.8

        local controlSpawnBorder = interop.mcm.compass:createThinBorder { id = tes3ui.registerID("sb_compass_border") }
        controlSpawnBorder.widthProportional = 1
        controlSpawnBorder.heightProportional = 1

        if (hudCustomiser) then
            hudCustomiser:registerElement("sb_compass", "Safebox's Compass", {
                positionX = interop.mcm.compass.absolutePosAlignX,
                positionY = interop.mcm.compass.absolutePosAlignY,
                width     = interop.mcm.compass.width,
                height    = interop.mcm.compass.height,
                visible   = true
            }, {
                position   = true,
                size       = true,
                visibility = false
            })
        end
    end
    for _, event in ipairs(interop.mcm.uiEvents) do
        if (event[1] == tes3.event.uiActivated) then
            event[2](e)
        end
    end
end

local function initializedCallback(e)
    event.register(tes3.event.objectInvalidated, objectInvalidatedCallback)
    event.register(tes3.event.simulate, simulateCallback)
    event.register(tes3.event.referenceActivated, referenceActivatedCallback)
    event.register(tes3.event.referenceDeactivated, referenceDeactivatedCallback)
    event.register(tes3.event.cellChanged, interop.refreshUI)
    event.register(tes3.event.loaded, interop.refreshUI)
    event.register(tes3.event.uiActivated, uiActivatedCallback, { filter = "MenuMulti" })
end
event.register("initialized", initializedCallback)
