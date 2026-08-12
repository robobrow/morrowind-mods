-- Hide Bustling Vivec palace zealots at Vivec Temple approaches.
-- Session-only (no CELL/FRMR DELE). Kado patch for Bustling Vivec (do not edit upstream Bustling folder).
local modName = "Kado Bustling Palace Zealots"

local CELL_ID = "vivec, temple"
local HIDE_IDS = {
	["vvc_ordinator_zealot_00"] = true,
	["vvc_ordinator_zealot_01"] = true,
}
local GRIDS = {
	["3,-13"] = true,
	["4,-13"] = true,
	["3,-14"] = true,
	["4,-14"] = true,
}

local function gridKey(cell)
	if not cell or cell.gridX == nil or cell.gridY == nil then
		return nil
	end
	return string.format("%d,%d", cell.gridX, cell.gridY)
end

local function hideInCell(cell)
	if not cell or cell.isInterior then
		return
	end
	if not cell.id or cell.id:lower() ~= CELL_ID then
		return
	end
	local key = gridKey(cell)
	if not key or not GRIDS[key] then
		return
	end

	for ref in cell:iterateReferences(tes3.objectType.npc) do
		local object = ref.object
		if object and HIDE_IDS[object.id:lower()] and not ref.disabled then
			ref:disable({ modify = false })
			if ref.sceneNode then
				ref.sceneNode.appCulled = true
			end
			mwse.log("[%s] Hid %s at %s (%s)", modName, object.id, cell.id, key)
		end
	end
end

event.register(tes3.event.cellChanged, function(e)
	hideInCell(e.cell)
end, { priority = 1000 })

event.register(tes3.event.loaded, function()
	hideInCell(tes3.getPlayerCell())
end, { priority = 1000 })

mwse.log("[%s] Loaded", modName)
