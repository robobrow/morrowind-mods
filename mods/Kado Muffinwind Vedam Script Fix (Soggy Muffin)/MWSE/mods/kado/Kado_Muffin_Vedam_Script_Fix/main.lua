--[[
  Kado Muffin Vedam Script Fix
  Soggy Muffin scripts cg2_drenconvo / cg2_drenmove still PositionCell
  "cg2_vedam dren", while Muffinwind places cg2_Vedam DrenMuchAdo.
]]

local MOD = "Kado Muffin Vedam Script Fix"
local NEW = "cg2_Vedam DrenMuchAdo"
local SCRIPTS = { "cg2_drenconvo", "cg2_drenmove" }

local function rewrite(id)
	local script = tes3.getObject(id)
	if not script or not script.text then
		return
	end
	local text = script.text
	local updated = text
	-- lowercase script refs first
	updated = updated:gsub("cg2_vedam dren", NEW)
	-- remaining exact old ID (not already MuchAdo)
	updated = updated:gsub("cg2_Vedam Dren([^M]|$)", NEW .. "%1")
	if updated ~= text then
		script.text = updated
		mwse.log("[%s] Rewrote script %s -> %s", MOD, id, NEW)
	end
end

event.register(tes3.event.initialized, function()
	for _, id in ipairs(SCRIPTS) do
		rewrite(id)
	end
	mwse.log("[%s] initialized", MOD)
end)
