-- Kado Cory Script Fix
-- MWSE recompile() of 1A_comp_coryScript crashes the script compiler at startup (native CTD).
-- Apply the script fix manually with MWEdit instead (see tools/launch_mwedit_cory_fix.bat).

local modName = "Kado Cory Script Fix"

mwse.log(
	"[%s] Startup recompile disabled (crashes ScriptCompiler). Use MWEdit on 1A_comp_coryScript — see scripts/1A_comp_coryScript_fixed.txt",
	modName
)
