--[[
  Kado Suran Pearl Keep Hide Waterfalls
  Keeps White Suran Pearl rooftops; hides Landscape Waterfalls MW
  Ex_Vivec_waterfall_* in exterior Suran so they do not z-fight Pearl.
  Mutually exclusive with the other Kado Suran waterfall/corner hide variants.
]]

local MOD = "Kado Suran Pearl Keep Hide Waterfalls"
local CELL = "suran"
local HIDE = {
	["ex_vivec_waterfall_01"] = true,
	["ex_vivec_waterfall_02"] = true,
	["ex_vivec_waterfall_03"] = true,
}

local function isSuran(cell)
	if not cell or cell.isInterior then
		return false
	end
	if (cell.displayName or ""):lower() == CELL then
		return true
	end
	-- Suran exterior is grid (6, -7)
	return cell.gridX == 6 and cell.gridY == -7
end

local function hideInCell(cell)
	if not isSuran(cell) then
		return
	end
	for ref in cell:iterateReferences(tes3.objectType.static) do
		local id = ref.object and ref.object.id and ref.object.id:lower()
		if id and HIDE[id] then
			ref:disable()
			if ref.sceneNode then
				ref.sceneNode.appCulled = true
			end
		end
	end
end

local function run()
	hideInCell(tes3.getPlayerCell())
end

event.register(tes3.event.cellChanged, function(e)
	hideInCell(e.cell)
end)
event.register(tes3.event.loaded, run)
event.register(tes3.event.initialized, function()
	mwse.log("[%s] initialized", MOD)
end)

