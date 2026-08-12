--[[
  Kado Ablutions Hygiene Calm Fix
  - Pre-init Ablutions player.data early (loaded / MenuMulti / cellChanged).
  - VFS override: MWSE/mods/TribalLu/HygieneBar/main.lua (nil-safe fillbar reads).
  - VFS override: MWSE/mods/biltjan/illusion/calm/main.lua (nil-caster guard).
]]

local MOD = "Kado Ablutions Hygiene Calm Fix"

--- Seed Ablutions fields so Hygiene never indexes nil.
--- Safe to call before/after loaded; no-ops if player.data is unavailable.
local function ensureAblutionsData()
	local player = tes3.player
	if not player then
		return false
	end
	local pdata = player.data
	if not pdata then
		return false
	end

	local d = pdata.VvardenfellAblutions
	if type(d) ~= "table" then
		d = {}
		pdata.VvardenfellAblutions = d
		-- Re-read in case the data proxy replaced the table.
		d = pdata.VvardenfellAblutions
		if type(d) ~= "table" then
			return false
		end
	end

	if d.hygiene == nil then
		d.hygiene = 0
	end
	if d.currentDirtLevel == nil then
		d.currentDirtLevel = 0
	end
	if d.ashy == nil then
		d.ashy = false
	end
	if d.blighty == nil then
		d.blighty = false
	end
	return true
end

-- Before Hygiene HUD Bars (default priority 0) builds fillbars on MenuMulti.
event.register(tes3.event.loaded, ensureAblutionsData, { priority = 2000 })
event.register(tes3.event.cellChanged, ensureAblutionsData, { priority = 2000 })
event.register(tes3.event.uiActivated, ensureAblutionsData, {
	filter = "MenuMulti",
	priority = 3000,
})
-- Catch any other early UI that might touch Hygiene paths.
event.register(tes3.event.uiActivated, ensureAblutionsData, { priority = 2100 })

event.register(tes3.event.initialized, function()
	mwse.log(
		"[%s] initialized (Ablutions pre-init + Hygiene/Permanent Calm VFS overrides)",
		MOD
	)
end)
