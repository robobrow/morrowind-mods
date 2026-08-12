-- Cap OIIA Ethel (_ma_OIIA) movement stats in Arrille's — author CREA has Spd 225 / Agi 255.
local modName = "Kado Ethel Speed Fix"
local CELL_ARRILLE = "seyda neen, arrille's tradehouse"
local ETHEL_ID = "_ma_oiia"
local TARGET_SPEED = 20
local TARGET_AGILITY = 50

---@type table<integer, boolean>
local fixedRefs = {}

local function fixEthelRef(ref)
	if not ref or ref.disabled then return false end
	local key = ref.id
	if key and fixedRefs[key] then return false end
	local oid = ref.object and ref.object.id
	if not oid or oid:lower() ~= ETHEL_ID then return false end
	local mobile = ref.mobile
	if not mobile then return false end

	local ok, err = pcall(function()
		mobile.speed = TARGET_SPEED
		mobile.agility = TARGET_AGILITY
		if key then
			fixedRefs[key] = true
		end
	end)
	if not ok then
		mwse.log("[%s] fixEthelRef failed: %s", modName, err)
		return false
	end
	mwse.log("[%s] Capped %s speed=%d agility=%d", modName, oid, TARGET_SPEED, TARGET_AGILITY)
	return true
end

local function fixEthelInCell(cell)
	if not cell or not cell.isInterior then return end
	local id = cell.id and cell.id:lower() or ""
	if id ~= CELL_ARRILLE then return end
	timer.start({
		type = timer.real,
		duration = 0.15,
		callback = function()
			local ok, err = pcall(function()
				for ref in cell:iterateReferences(tes3.objectType.creature) do
					fixEthelRef(ref)
				end
			end)
			if not ok then
				mwse.log("[%s] fixEthelInCell error: %s", modName, err)
			end
		end,
	})
end

event.register(tes3.event.cellChanged, function(e)
	fixEthelInCell(e.cell)
end)

event.register(tes3.event.loaded, function()
	fixEthelInCell(tes3.getPlayerCell())
end)

mwse.log("[%s] Loaded (Ethel speed cap %d)", modName, TARGET_SPEED)
