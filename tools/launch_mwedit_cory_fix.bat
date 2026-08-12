@echo off
REM Launch MWEdit for Cory script recompile (Kado profile).
REM MWEdit is GUI-only — compile manually, then save the active plugin.
setlocal
set MWEDIT_ROOT=C:\Games\Morrowind mods\Tools\MWEdit
set GAME_DATA=C:\Games\Steam\steamapps\common\Morrowind\Data Files
set CORY_MOD=C:\Games\Morrowind mods\Mods\Cory - Dog Companion
set PATCH_MOD=C:\Games\Morrowind mods\Mods\Kado Cory Script Fix

if not exist "%MWEDIT_ROOT%\MWEdit.exe" (
  echo ERROR: MWEdit.exe not found at %MWEDIT_ROOT%
  exit /b 1
)

echo.
echo MWEdit path: %MWEDIT_ROOT%
echo Game data:   %GAME_DATA%
echo.
echo Cory script fix workflow:
echo   1. MWEdit opens — set Game Data Path to Data Files if prompted.
echo   2. File -^> Open: tick Morrowind.esm, Tribunal.esm, Bloodmoon.esm,
echo      Cory - Dog Companion.esp, and Kado Cory Script Fix.esp
echo   3. Set Kado Cory Script Fix.esp as Active.
echo   4. Scripts — open 1A_comp_coryScript (or import fixed text from):
echo      %PATCH_MOD%\scripts\1A_comp_coryScript_fixed.txt
echo   5. Save script (compiles on save). File -^> Save Active Plugin.
echo   6. After save, you can disable MWSE\mods\KadoCoryFix (ESP-only fix).
echo.
start "" "%MWEDIT_ROOT%\MWEdit.exe"
endlocal
