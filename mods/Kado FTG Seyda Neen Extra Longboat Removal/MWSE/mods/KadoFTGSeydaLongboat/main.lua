-- Hide only Five Toes Guild's disconnected longboat outside Seyda Neen.
-- Session-only: avoids CELL/FRMR deletion records that can break MGE distant land.
local modName = "Kado FTG Seyda Longboat Removal"
local CELL_ID = "seyda neen"
local BOAT_ID = "ex_longboat"
local TARGET_X = -12347.465
local TARGET_Y = -72476.453
local RADIUS_SQ = 64.0 * 64.0

local function hideFTGBoat(cell)
	if not cell or cell.isInterior then return end
	if not cell.id or cell.id:lower() ~= CELL_ID then return end

	for ref in cell:iterateReferences(tes3.objectType.static) do
		local object = ref.object
		local position = ref.position
		if object and object.id:lower() == BOAT_ID and position then
			local dx = position.x - TARGET_X
			local dy = position.y - TARGET_Y
			if dx * dx + dy * dy <= RADIUS_SQ then
				ref:disable()
				ref.modified = false
				mwse.log(
					"[%s] Hid FTG ex_longboat at %.1f, %.1f",
					modName,
					position.x,
					position.y
				)
			end
		end
	end
end

event.register(tes3.event.cellChanged, function(e)
	hideFTGBoat(e.cell)
end, { priority = 1000 })

event.register(tes3.event.loaded, function()
	hideFTGBoat(tes3.getPlayerCell())
end, { priority = 1000 })

mwse.log("[%s] Loaded", modName)
