-- Hide Clean Vivec Cottage's restored Ex_longboat02 in Foreign Quarter (4,-10).
-- Vivec Docks deletes the vanilla boat and places its own; Cottage re-adds one
-- at ~35855,-73948, creating a facing duplicate pair.
local modName = "Kado Clean Vivec Cottage Longboat Hide"
local CELL_ID = "vivec, foreign quarter"
local BOAT_ID = "ex_longboat02"
local TARGET_X = 35855.656
local TARGET_Y = -73948.430
local RADIUS_SQ = 128.0 * 128.0

local function hideCottageBoat(cell)
	if not cell or cell.isInterior then return end
	if not cell.id or not cell.id:lower():find(CELL_ID, 1, true) then return end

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
					"[%s] Hid Cottage Ex_longboat02 at %.1f, %.1f",
					modName,
					position.x,
					position.y
				)
			end
		end
	end
end

event.register(tes3.event.cellChanged, function(e)
	hideCottageBoat(e.cell)
end, { priority = 1000 })

event.register(tes3.event.loaded, function()
	hideCottageBoat(tes3.getPlayerCell())
end, { priority = 1000 })

mwse.log("[%s] Loaded", modName)
