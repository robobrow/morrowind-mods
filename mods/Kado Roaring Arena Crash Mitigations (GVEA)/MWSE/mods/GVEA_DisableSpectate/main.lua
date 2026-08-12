-- Roaring Arena: Auto-enable "fewer spectators" on every load
-- GVEA_DisableSpectate = 1 disables arena spectators (reduces crash risk in Vivec)
-- Disable this mod in MO2 to restore normal spectator count

local function setFewerSpectators()
    if tes3.isModActive("RoaringArena.esp") or tes3.isModActive("RoaringArena.esm") then
        local glob = tes3.findGlobal("GVEA_DisableSpectate")
        if glob then
            glob.value = 1
            mwse.log("[GVEA_DisableSpectate] Set GVEA_DisableSpectate to 1 (fewer spectators)")
        end
    end
end

event.register("loaded", setFewerSpectators)
