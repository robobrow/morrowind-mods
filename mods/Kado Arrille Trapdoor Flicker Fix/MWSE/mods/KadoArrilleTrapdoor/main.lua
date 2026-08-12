-- Kado Arrille Trapdoor Flicker Fix (MWSE-only)
-- Interior: duplicate trapdoor + Z nudge; attic floorcover z-fight.
-- Exterior floaters: visual hide only (no save modification — mass disable CTD'd Seyda).

local modName = "Kado Arrille Trapdoor Flicker Fix"
local CELL_MAIN = "seyda neen, arrille's tradehouse"
local CELL_ATTIC = "seyda neen, arrille's tradehouse attic"
local TRAP_ID = "dim_com_m_trapdoor_b"
local FLOORCOVER_ID = "dim_bc_in_floorcover"
local TARGET_Z = 521.0

local SEYDA_EXTERIOR = "seyda neen"
local ARRILLE_X = -11249.0
local ARRILLE_Y = -70433.0
local EXTERIOR_RADIUS = 3200.0
local EXTERIOR_FLOAT_IDS = {
	flora_bc_moss_16 = true,
	furn_de_rope_06_unique = true,
}

---@type table<integer, boolean>
local hiddenExterior = {}

local function sameId(a, b)
	return a and b and a:lower() == b:lower()
end

local function disableRef(ref, reason, persist)
	if not ref or ref.disabled then return end
	ref:disable({ modify = persist == true })
	if ref.sceneNode then
		ref.sceneNode.appCulled = true
	end
	mwse.log("[%s] Disabled %s (%s)", modName, ref.object.id, reason)
end

local function hideExteriorFloater(ref)
	local key = ref and ref.id
	if not key or hiddenExterior[key] then return end
	if ref.sceneNode then
		ref.sceneNode.appCulled = true
	end
	-- Session-only hide; do not mark modified (save-safe).
	ref:disable({ modify = false })
	hiddenExterior[key] = true
end

local function fixMainTradehouse(cell)
	local traps = {}
	for ref in cell:iterateReferences(tes3.objectType.door) do
		if sameId(ref.object.id, TRAP_ID) and not ref.disabled then
			table.insert(traps, ref)
		end
	end

	if #traps == 0 then
		return
	end

	table.sort(traps, function(a, b)
		local pa, pb = a.position, b.position
		local da = (pa.x + 566) ^ 2 + (pa.y + 434) ^ 2
		local db = (pb.x + 566) ^ 2 + (pb.y + 434) ^ 2
		return da < db
	end)

	local keep = traps[1]
	for i = 2, #traps do
		disableRef(traps[i], "duplicate trapdoor", true)
	end

	if keep and keep.position then
		local p = keep.position
		local nearHatch = math.abs(p.x + 566) < 80 and math.abs(p.y + 434) < 80
		if nearHatch and math.abs(p.z - TARGET_Z) > 0.25 then
			local ok, err = pcall(function()
				keep.position = tes3vector3.new(p.x, p.y, TARGET_Z)
				keep.modified = true
				if keep.sceneNode then
					keep.sceneNode.translation = keep.position
					keep.sceneNode:update()
				end
			end)
			if ok then
				mwse.log("[%s] Trapdoor Z set to %.1f (was %.1f)", modName, TARGET_Z, p.z)
			else
				mwse.log("[%s] Trapdoor Z nudge failed: %s", modName, err)
			end
		end
	end
end

local function fixAttic(cell)
	local killed = 0
	for ref in cell:iterateReferences(tes3.objectType.static) do
		if sameId(ref.object.id, FLOORCOVER_ID) and not ref.disabled then
			local p = ref.position
			if p and math.abs(p.z - 14934.464) < 2 then
				local nearHatch = (math.abs(p.x - 3802) < 40 and math.abs(p.y - 3771) < 40)
					or (math.abs(p.x - 3803) < 40 and math.abs(p.y - 4020) < 40)
				if nearHatch then
					disableRef(ref, "attic floorcover z-fight", true)
					killed = killed + 1
				end
			end
		end
	end
	if killed > 0 then
		mwse.log("[%s] Removed %d attic floor cover(s)", modName, killed)
	end
end

local function fixExteriorFloaters(cell)
	if not cell or cell.isInterior then return end
	local id = cell.id and cell.id:lower() or ""
	if not id:find(SEYDA_EXTERIOR, 1, true) then return end

	local hidden = 0
	for ref in cell:iterateReferences({ tes3.objectType.static, tes3.objectType.activator, tes3.objectType.flora }) do
		local oid = ref.object and ref.object.id:lower() or ""
		if EXTERIOR_FLOAT_IDS[oid] and ref.position then
			local p = ref.position
			local dx, dy = p.x - ARRILLE_X, p.y - ARRILLE_Y
			if (dx * dx + dy * dy) <= (EXTERIOR_RADIUS * EXTERIOR_RADIUS) then
				hideExteriorFloater(ref)
				hidden = hidden + 1
			end
		end
	end
	if hidden > 0 then
		mwse.log("[%s] Hid %d exterior floater(s) outside Arrille (session-only)", modName, hidden)
	end
end

local function onCell(cell)
	if not cell then return end
	local ok, err = pcall(function()
		if cell.isInterior then
			local id = cell.id and cell.id:lower() or ""
			if id == CELL_MAIN then
				fixMainTradehouse(cell)
			elseif id == CELL_ATTIC then
				fixAttic(cell)
			end
		else
			fixExteriorFloaters(cell)
		end
	end)
	if not ok then
		mwse.log("[%s] onCell error: %s", modName, err)
	end
end

event.register(tes3.event.cellChanged, function(e)
	onCell(e.cell)
end)

event.register(tes3.event.loaded, function()
	timer.delayOneFrame(function()
		onCell(tes3.getPlayerCell())
	end)
end)

mwse.log("[%s] MWSE trapdoor Z=%.0f (exterior hide save-safe)", modName, TARGET_Z)
