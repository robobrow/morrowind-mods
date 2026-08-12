-- Kado Andromeda Fast Travel Fix
-- Intercepts Andromeda signs; delayed legacy PositionCell after menu exit (tes3.positionCell CTDs on this load order).
-- Does NOT alter companion teleport — Balmora cell content handled by Kado Moon Sugar Balmora MWSE.

local modName = "Kado Andromeda Fast Travel Fix"

local destinations = {
	["SG_AldRuhn"] = { label = "Ald-Ruhn", cell = "Ald-Ruhn", x = -18128, y = 52389, z = 1751, rot = 80 },
	["SG_AldVelothi"] = { label = "Ald Velothi", cell = "Ald Velothi", x = -84277, y = 123038, z = 1033, rot = 349 },
	["SG_Balmora"] = { label = "Balmora", cell = "Balmora", x = -22044, y = -19122, z = 354, rot = 336 },
	["SG_Buckmoth"] = { label = "Buckmoth Legion Fort", cell = "Buckmoth Legion Fort", x = -11111, y = 42921, z = 2464, rot = 266 },
	["SG_Caldera"] = { label = "Caldera", cell = "Caldera", x = -10350, y = 16401, z = 1291, rot = 355 },
	["SG_CalderaMine"] = { label = "Caldera Mining Company", cell = "West Gash Region", x = -21795, y = 15709, z = 1947, rot = 211 },
	["SG_DagonFel"] = { label = "Dagon Fel", cell = "Dagon Fel", x = -58182, y = 181627, z = 579, rot = 73 },
	["SG_Ebonheart"] = { label = "Ebonheart", cell = "Ebonheart", x = 18070, y = -98352, z = 228, rot = 162 },
	["SG_Ghostgate"] = { label = "Ghostgate", cell = "Ghostgate", x = 20079, y = 36716, z = 879, rot = 7 },
	["SG_GnaarMok"] = { label = "Gnaar Mok", cell = "Gnaar Mok", x = -59247, y = 28487, z = 23, rot = 235 },
	["SG_Gnisis"] = { label = "Gnisis", cell = "Gnisis", x = -78990, y = 90180, z = 1040, rot = 258 },
	["SG_HlaOad"] = { label = "Hla Oad", cell = "Hla Oad", x = -44934, y = -40278, z = 538, rot = 314 },
	["SG_Khuul"] = { label = "Khuul", cell = "Khuul", x = -66782, y = 138540, z = 278, rot = 330 },
	["SG_MaarGan"] = { label = "Maar Gan", cell = "Maar Gan", x = -24513, y = 101217, z = 1551, rot = 83 },
	["SG_MolagMar"] = { label = "Molag Mar", cell = "Molag Mar", x = 102170, y = -58334, z = 613, rot = 152 },
	["SG_Moonmoth"] = { label = "Moonmoth Legion Fort", cell = "Moonmoth Legion Fort", x = -7534, y = -18859, z = 728, rot = 59 },
	["SG_MountAssarnibibi"] = { label = "Mount Assarnibibi", cell = "Mount Assarnibibi", x = -120709, y = -32221, z = 4589, rot = 0 },
	["SG_MountKand"] = { label = "Mount Kand", cell = "Mount Kand", x = 97680, y = -39736, z = 5815, rot = 287 },
	["SG_Pelagiad"] = { label = "Pelagiad", cell = "Pelagiad", x = -46, y = -56713, z = 1226, rot = 85 },
	["SG_SeydaNeen"] = { label = "Seyda Neen", cell = "Seyda Neen", x = -11518, y = -67361, z = 252, rot = 172 },
	["SG_Suran"] = { label = "Suran", cell = "Suran", x = 56091, y = -49032, z = 485, rot = 179 },
	["SG_TelVos"] = { label = "Tel Vos", cell = "Tel Vos", x = 85148, y = 115182, z = 2443, rot = 350 },
	["SG_Vivec"] = { label = "Vivec", cell = "Vivec", x = 30233, y = -73613, z = 465, rot = 189 },
	["SG_Vos"] = { label = "Vos", cell = "Vos", x = 91980, y = 116080, z = 1489, rot = 17 },
}

---@type table|nil
local pendingTravel = nil

local function travelHours(fromX, fromY, toX, toY)
	local dx, dy = toX - fromX, toY - fromY
	return math.sqrt(dx * dx + dy * dy) / 8000
end

local function executeTravel(dest)
	local player = tes3.mobilePlayer
	if not player then
		mwse.log("[%s] No mobilePlayer for travel to %s", modName, dest.label)
		return
	end

	local pos = player.position
	local hours = travelHours(pos.x, pos.y, dest.x, dest.y)
	local cmd = string.format(
		'Player->PositionCell %.0f %.0f %.0f %.0f "%s"',
		dest.x, dest.y, dest.z, dest.rot, dest.cell
	)
	mwse.log("[%s] Travel: %s", modName, cmd)
	tes3.runLegacyScript({
		command = cmd,
		source = tes3.compilerSource.console,
	})

	local gameHour = tes3.findGlobal("GameHour")
	if gameHour then
		gameHour.value = gameHour.value + hours
	end
	tes3.messageBox(string.format("Hours Travelled, %.1f", hours))
end

local function queueTravel(dest)
	pendingTravel = dest
	tes3ui.leaveMenuMode()
end

event.register(tes3.event.menuExit, function()
	local dest = pendingTravel
	if not dest then return end
	pendingTravel = nil

	timer.start({
		type = timer.real,
		duration = 0.75,
		callback = function()
			timer.delayOneFrame(function()
				timer.delayOneFrame(function()
					timer.delayOneFrame(function()
						timer.delayOneFrame(function()
							timer.delayOneFrame(function()
								executeTravel(dest)
							end)
						end)
					end)
				end)
			end)
		end,
	})
end)

local function destinationForReference(ref)
	if not ref then return nil end
	local script = ref.object and ref.object.script or ref.script
	if script and destinations[script.id] then
		return destinations[script.id]
	end
	local base = ref.baseObject
	if base and base.script and destinations[base.script.id] then
		return destinations[base.script.id]
	end
	return nil
end

event.register(tes3.event.activate, function(e)
	if e.activator ~= tes3.player then return end
	if e.activationBlocked then return end
	local dest = destinationForReference(e.target)
	if not dest then return end

	e.block = true
	tes3ui.showMessageMenu({
		message = string.format("Do you wish to travel to %s?", dest.label),
		buttons = {
			{ text = "Yes", callback = function() queueTravel(dest) end },
			{ text = "No" },
		},
	})
	return false
end, { priority = 1000 })

local nDest = 0
for _ in pairs(destinations) do nDest = nDest + 1 end
mwse.log("[%s] Loaded %d Andromeda sign destinations (delayed legacy PositionCell)", modName, nDest)
