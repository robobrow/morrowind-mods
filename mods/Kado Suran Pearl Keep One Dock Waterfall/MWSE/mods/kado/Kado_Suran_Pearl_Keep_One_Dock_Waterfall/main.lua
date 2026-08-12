--[[
  Kado Suran Pearl Keep One Dock Waterfall
  Keeps White Suran Pearl rooftops.
  Hides Landscape Waterfalls MW cascades in Suran except the dock-side
  Ex_Vivec_waterfall_03 at ~51826, -53280 (closest to the docks).
  Mutually exclusive with the other Kado Suran waterfall/corner hide variants.
]]

local MOD = "Kado Suran Pearl Keep One Dock Waterfall"
local CELL = "suran"

-- Landscape Waterfalls MW (OTR) Suran dock-side cascade
local KEEP_POS = { x = 51825.910, y = -53279.930, z = 69.392 }
local KEEP_RADIUS = 50

local WF = {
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

local function dist2(a, b)
	local dx = a.x - b.x
	local dy = a.y - b.y
	local dz = a.z - b.z
	return dx * dx + dy * dy + dz * dz
end

local function hideInCell(cell)
	if not isSuran(cell) then
		return
	end
	local keepR2 = KEEP_RADIUS * KEEP_RADIUS
	for ref in cell:iterateReferences(tes3.objectType.static) do
		local id = ref.object and ref.object.id and ref.object.id:lower()
		if id and WF[id] and ref.position then
			if dist2(ref.position, KEEP_POS) > keepR2 then
				ref:disable()
				if ref.sceneNode then
					ref.sceneNode.appCulled = true
				end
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

