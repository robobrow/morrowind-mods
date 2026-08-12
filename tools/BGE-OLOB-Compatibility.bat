@echo off
REM Strip Balmora guild/temple interiors from OLOB so Balmora Guilds Expanded can own them.
REM Mirrors BGE-BCOM-Compatibility.bat, but targets Odai - Lifeblood of Balmora.esp (OLOB).
REM
REM MO2: run this on the OLOB ESP that actually wins on the LEFT panel.
REM      Your stack uses: OLOB Patch Project - Luce Edition\Odai - Lifeblood of Balmora.esp
REM Also cleans the base OLOB copy so either left-panel winner stays consistent.
REM
REM Requires tes3cmd.exe on PATH or in this folder / Morrowind folder.
REM Rerun after updating OLOB / Luce Edition.

setlocal
set "TES3CMD=tes3cmd.exe"
where tes3cmd.exe >nul 2>&1
if errorlevel 1 (
  if exist "%~dp0tes3cmd.exe" set "TES3CMD=%~dp0tes3cmd.exe"
  if exist "C:\Games\Steam\steamapps\common\Morrowind\tes3cmd.exe" set "TES3CMD=C:\Games\Steam\steamapps\common\Morrowind\tes3cmd.exe"
)

set "OLOB_LUCE=C:\Games\Morrowind mods\Mods\OLOB Patch Project - Luce Edition\Odai - Lifeblood of Balmora.esp"
set "OLOB_BASE=C:\Games\Morrowind mods\Mods\Odai - Lifeblood of Balmora\Odai - Lifeblood of Balmora.esp"

echo Using: %TES3CMD%
echo.

call :strip_olob "%OLOB_LUCE%"
call :strip_olob "%OLOB_BASE%"

echo.
echo Done. Keep load order: Odai - Lifeblood of Balmora.esp BEFORE Balmora Guilds Expanded.ESP
echo Re-run TES3Merge if you use Merged Objects.
pause
goto :eof

:strip_olob
set "ESP=%~1"
if not exist "%ESP%" (
  echo SKIP missing: %ESP%
  goto :eof
)
echo === Stripping guild/temple cells from:
echo     %ESP%

REM Interior cells BGE overhauls (same IDs as BCOM bat where present in OLOB)
"%TES3CMD%" delete --backup-dir tes3cmdbck --hide-backups --exact-id "balmora, guild of fighters" "%ESP%"
"%TES3CMD%" delete --backup-dir tes3cmdbck --hide-backups --exact-id "balmora, guild of mages" "%ESP%"
"%TES3CMD%" delete --backup-dir tes3cmdbck --hide-backups --exact-id "balmora, temple" "%ESP%"

REM Interior pathgrids OLOB ships for those halls (BGE should supply its own)
"%TES3CMD%" delete --backup-dir tes3cmdbck --hide-backups --type pgrd --exact-id "Balmora, Guild of Fighters" "%ESP%"
"%TES3CMD%" delete --backup-dir tes3cmdbck --hide-backups --type pgrd --exact-id "Balmora, Guild of Mages" "%ESP%"

REM BGE-only cells are not in OLOB; no need to delete private quarters / kitchen / etc.
echo.
goto :eof
