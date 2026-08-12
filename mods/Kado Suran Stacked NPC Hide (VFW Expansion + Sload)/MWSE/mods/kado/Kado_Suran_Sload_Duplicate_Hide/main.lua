--[[
  Kado Suran Sload Duplicate Hide
  Vanilla Friendly Wearables Expansion.esm and Sload and Slavers.ESP both place
  mwc_slave_005 / mwc_slave_006 / mwc_slaver_13 at the same Suran XYZ with
  different FRMR indices, which stacks identical twins.
  Keep the first live ref of each ID; disable the rest.
]]

local MOD = "Kado Suran Sload Duplicate Hide"
local CELL = "suran"
local IDS = {
	["mwc_slave_005"] = true, -- Adelaisa Cines
	["mwc_slave_006"] = true, -- Bili Tharyon
	["mwc_slaver_13"] = true, -- Dreyla Ves
}

local function isSuran(cell)
	if not cell or cell.isInterior then
		return false
	end
	if (cell.displayName or ""):lower() == CELL then
		return true
	end
	return cell.gridX == 6 and cell.gridY == -7
end

local function hideDupes(cell)
	if not isSuran(cell) then
		return
	end
	local seen = {}
	for ref in cell:iterateReferences(tes3.objectType.npc) do
		local id = ref.object and ref.object.id and ref.object.id:lower()
		if id and IDS[id] then
			if seen[id] then
				ref:disable()
				if ref.sceneNode then
					ref.sceneNode.appCulled = true
				end
				mwse.log("[%s] Hid duplicate %s", MOD, id)
			else
				seen[id] = true
			end
		end
	end
end

local function run()
	hideDupes(tes3.getPlayerCell())
end

event.register(tes3.event.cellChanged, function(e)
	hideDupes(e.cell)
end, { priority = 1000 })
event.register(tes3.event.loaded, run, { priority = 1000 })
event.register(tes3.event.initialized, function()
	mwse.log("[%s] initialized", MOD)
end)
