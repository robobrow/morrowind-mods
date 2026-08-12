--[[
  Kado DRIP Price Multiplier
  MCM + post-scale of mer.drip Loot:applyValueModifiers.

  Requires DRIP (mer.drip). Place below DRIP on the left panel.
  Only affects newly dripified items — not gear already on a save.
]]

local MOD = "Kado DRIP Price Multiplier"
local CONFIG_PATH = "kado_drip_price"

local config = mwse.loadConfig(CONFIG_PATH, {
	enabled = true,
	--- Percent of DRIP's calculated gold value to keep (100 = unchanged).
	pricePercent = 50,
})

local function registerMCM()
	local template = mwse.mcm.createTemplate(MOD)
	template:saveOnClose(CONFIG_PATH, config)
	template:register()

	local page = template:createSideBarPage{ label = "Settings" }
	page.sidebar:createInfo{
		text = "Scales the gold value DRIP assigns when it generates a modifier item.\n\n"
			.. "Does not rewrite items already in inventories/saves.\n"
			.. "Requires DRIP (Merlord) to be installed and enabled.",
	}

	page:createOnOffButton{
		label = "Enable price scaling",
		description = "When off, DRIP prices are left untouched.",
		variable = mwse.mcm.createTableVariable{ id = "enabled", table = config },
	}

	page:createSlider{
		label = "Price percent: %s%%",
		description = "Applied after DRIP finishes its own value math "
			.. "(flat modifier values, valueMulti, wild bonus).\n\n"
			.. "50 = half DRIP's price. 100 = no change. 25 = quarter.\n"
			.. "Default: 50.",
		min = 5,
		max = 200,
		step = 5,
		jump = 10,
		variable = mwse.mcm.createTableVariable{ id = "pricePercent", table = config },
	}
end

event.register("modConfigReady", registerMCM)

local function patchDripLoot()
	local ok, Loot = pcall(require, "mer.drip.components.Loot")
	if not ok or not Loot or type(Loot.applyValueModifiers) ~= "function" then
		mwse.log("[%s] mer.drip.components.Loot not found — install/enable DRIP", MOD)
		return
	end

	if Loot._kadoPricePatched then
		return
	end

	local original = Loot.applyValueModifiers
	function Loot:applyValueModifiers(...)
		original(self, ...)
		if not config.enabled then
			return
		end
		if not self.object or not self.object.value then
			return
		end
		local pct = tonumber(config.pricePercent) or 100
		pct = math.clamp(pct, 1, 500)
		local scaled = math.floor(self.object.value * (pct / 100) + 0.5)
		self.object.value = math.max(1, scaled)
	end

	Loot._kadoPricePatched = true
	mwse.log("[%s] Patched Loot:applyValueModifiers (pricePercent=%s)", MOD, tostring(config.pricePercent))
end

-- Run late so DRIP has registered its modules.
event.register(tes3.event.initialized, patchDripLoot, { priority = -1000 })
