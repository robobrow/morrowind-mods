--[[
  Kado Suran Waterfalls Keep Hide Pearl Corners
  Keeps Landscape Waterfalls MW cascades; hides WhiteSuran_Complete
  bw_tr_corner_2 (and nearby bw_tr_* shoreline pieces) that z-fight them.
  Mutually exclusive with the other Kado Suran waterfall/corner hide variants.
]]

local MOD = "Kado Suran Waterfalls Keep Hide Pearl Corners"
local CELL = "suran"
local RADIUS = 500 -- game units from any Ex_Vivec_waterfall_*

local WF = {
	["ex_vivec_waterfall_01"] = true,
	["ex_vivec_waterfall_02"] = true,
	["ex_vivec_waterfall_03"] = true,
}

-- Always hide these Pearl shoreline pieces in Suran (all three sit on the waterline).
local ALWAYS = {
	["bw_tr_corner_2"] = true,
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

	local wfs = {}
	for ref in cell:iterateReferences(tes3.objectType.static) do
		local id = ref.object and ref.object.id and ref.object.id:lower()
		if id and WF[id] and ref.position then
			table.insert(wfs, ref.position:copy())
		end
	end

	for ref in cell:iterateReferences(tes3.objectType.static) do
		local id = ref.object and ref.object.id and ref.object.id:lower()
		if not id or not ref.position then
			-- skip
		else
			local hide = ALWAYS[id]
			if not hide and id:sub(1, 6) == "bw_tr_" then
				for _, wp in ipairs(wfs) do
					if ref.position:distance(wp) < RADIUS then
						hide = true
						break
					end
				end
			end
			if hide then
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

