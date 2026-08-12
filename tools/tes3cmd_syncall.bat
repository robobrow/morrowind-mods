@echo off
REM Sync master-file sizes for all active plugins (Abot / Mash64 workflow).
REM
REM BEFORE: Close Mash64 (otherwise it goes out of sync and complains).
REM RUN:    MO2 -> Executables -> "tes3cmd sync all masters" -> Run
REM         (Do NOT double-click this with MO2 closed — VFS + profile ini required.)
REM AFTER:  Check tools\tes3cmd_syncall_out.txt, then start Mash again.
REM
setlocal
cd /d "C:\Games\Steam\steamapps\common\Morrowind"

if not exist "tes3cmd.exe" (
    echo ERROR: tes3cmd.exe not found in %CD%
    pause
    exit /b 1
)

echo Syncing active plugins... log: tools\tes3cmd_syncall_out.txt
tes3cmd.exe header --synchronize --hide-backups --active > "tools\tes3cmd_syncall_out.txt" 2>&1
echo.
echo Done. Review tools\tes3cmd_syncall_out.txt for errors, then reopen Mash.
type "tools\tes3cmd_syncall_out.txt" | findstr /i /c:"Synchronized" /c:"ERROR" /c:"FATAL" /c:"MISSING"
echo.
pause
