-- Kado BoV Banner Crash Fix
-- ACTI ESP -> static mesh; delete windy refs before they render.

local modName = "Kado BoV Banner Crash Fix"
local WINDY_ID = "s3_banner02_windy"
local STATIC_MESH = "dbs\\dbs_bathbann.nif"

local function patchWindyDefinition()
	local obj = tes3.getObject(WINDY_ID)
	if not obj then
		return false
	end
	obj.mesh = STATIC_MESH
	obj.script = nil
	return true
end

local function deleteWindyRefs(cell)
	if not cell then return end
	local removed = 0
	for ref in cell:iterateReferences(tes3.objectType.activator) do
		if ref.object and ref.object.id == WINDY_ID and not ref.disabled then
			ref:delete()
			ref.modified = true
			removed = removed + 1
		end
	end
	if removed > 0 then
		mwse.log("[%s] Deleted %d %s ref(s) in %s", modName, removed, WINDY_ID, cell.displayName)
	end
end

event.register("initialized", function()
	patchWindyDefinition()
end)

event.register("referenceInitialized", function(e)
	local ref = e.reference
	if ref and ref.object and ref.object.id == WINDY_ID then
		ref:delete()
		ref.modified = true
	end
end, { priority = -100000 })

event.register(tes3.event.cellChanged, function(e)
	patchWindyDefinition()
	deleteWindyRefs(e.cell)
end, { priority = -100000 })

event.register(tes3.event.loaded, function()
	patchWindyDefinition()
	deleteWindyRefs(tes3.getPlayerCell())
end)

mwse.log("[%s] Active (ACTI override + delete for %s)", modName, WINDY_ID)
