#!/usr/bin/env python3
"""Kado Cory Script Fix — recompile 1A_comp_coryScript via MWSE (Option A without MWEdit GUI).

MWEdit has no CLI; MWSE tes3script:recompile() applies the same fixed source at startup.

Run: python tools/kado_cory_script_fix.py

MWEdit path (manual alternative): C:\\Games\\Morrowind mods\\Tools\\MWEdit\\MWEdit.exe
"""
from __future__ import annotations

import shutil
from pathlib import Path

OUT_DIR = Path(r"C:\Games\Morrowind mods\Mods\Kado Cory Script Fix (1A Companion)")
MWSE_MOD = OUT_DIR / "MWSE" / "mods" / "KadoCoryFix"
SCRIPT_SRC = OUT_DIR / "scripts" / "1A_comp_coryScript_fixed.txt"
MWEDIT_ROOT = Path(r"C:\Games\Morrowind mods\Tools\MWEdit")
STUB_ESP = OUT_DIR / "Kado Cory Script Fix.ESP"


def write_mwse_lua() -> Path:
    lua = MWSE_MOD / "main.lua"
    lua.parent.mkdir(parents=True, exist_ok=True)
    lua.write_text(
        """-- Kado Cory Script Fix
-- Recompiles 1A_comp_coryScript at startup (topicsAdded guard). Same fix as MWEdit Option A.

local modName = "Kado Cory Script Fix (1A Companion)"
local SCRIPT_ID = "1A_comp_coryScript"
local SCRIPT_FILE = "Data Files\\\\MWSE\\\\mods\\\\KadoCoryFix\\\\1A_comp_coryScript_fixed.txt"

local function readScriptText()
\tlocal file = io.open(SCRIPT_FILE, "rb")
\tif not file then
\t\treturn nil
\tend
\tlocal text = file:read("*a")
\tfile:close()
\t-- MWSE recompile requires CRLF line endings.
\ttext = text:gsub("\\r\\n", "\\n"):gsub("\\n", "\\r\\n")
\treturn text
end

event.register(tes3.event.initialized, function()
\tlocal script = tes3.findScript(SCRIPT_ID)
\tif not script then
\t\tmwse.log("[%s] ERROR: %s not found", modName, SCRIPT_ID)
\t\treturn
\tend
\tlocal text = readScriptText()
\tif not text then
\t\tmwse.log("[%s] ERROR: missing %s", modName, SCRIPT_FILE)
\t\treturn
\tend
\tif not script:recompile(text) then
\t\tmwse.log("[%s] ERROR: recompile failed for %s", modName, SCRIPT_ID)
\t\treturn
\tend
\tmwse.log("[%s] Recompiled %s (AddTopic once guard)", modName, SCRIPT_ID)
end)
""",
        encoding="utf-8",
    )
    return lua


def main() -> int:
    if not SCRIPT_SRC.is_file():
        print(f"Missing fixed script: {SCRIPT_SRC}")
        return 1

    lua_path = write_mwse_lua()
    dest_script = MWSE_MOD / "1A_comp_coryScript_fixed.txt"
    shutil.copy2(SCRIPT_SRC, dest_script)

    meta = OUT_DIR / "meta.ini"
    if not meta.exists():
        meta.write_text(
            "[General]\n"
            "gameName=Morrowind\n"
            "modid=0\n"
            "version=d2026.7.6\n"
            "newestVersion=\n"
            "category=0\n"
            "nexusFileStatus=1\n"
            "repository=Local\n",
            encoding="utf-8",
        )

    if STUB_ESP.exists():
        STUB_ESP.unlink()
        print(f"Removed stub ESP (not needed): {STUB_ESP.name}")

    print(f"Wrote {lua_path}")
    print(f"Wrote {dest_script}")
    print("Left panel only: enable Kado Cory Script Fix (no ESP in load order)")
    if MWEDIT_ROOT.is_dir():
        print(f"MWEdit manual path: {MWEDIT_ROOT / 'MWEdit.exe'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
