#!/usr/bin/env python3
"""Fix Thirsk Expanded + TOTSP setup for Kado profile.

- Remove duplicate Thirsk Expanded.esp from load order (keep RandomPal replacer only).
- Disable redundant left-panel mods (Thirsk Expanded-TOTSP compatible, thirskexpandedv).
- Sync Morrowind.ini [Game Files] from loadorder.txt.

Run with MO2 fully closed so disk edits are not overwritten on exit.
"""
from __future__ import annotations

import shutil
import sys
from datetime import datetime
from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
LOADORDER = PROFILE / "loadorder.txt"
MODLIST = PROFILE / "modlist.txt"
INI = PROFILE / "Morrowind.ini"
STAMP = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")

KEEP_PLUGIN = "Thirsk Expanded for TOTSP.ESP"
REMOVE_PLUGINS = {
    "Thirsk Expanded.esp",
    "Thirsk Expanded Family.esp",
}
DISABLE_MODS = {
    "Thirsk Expanded-TOTSP compatible",
    "thirskexpandedv",
}


def backup(path: Path) -> Path:
    dest = path.with_suffix(path.suffix + f".{STAMP}_before_thirsk_fix")
    shutil.copy2(path, dest)
    return dest


def fix_loadorder() -> list[str]:
    lines = LOADORDER.read_text(encoding="utf-8", errors="replace").splitlines()
    kept: list[str] = []
    removed: list[str] = []
    for line in lines:
        name = line.strip()
        if not name or name.startswith("#"):
            kept.append(line)
            continue
        if name in REMOVE_PLUGINS:
            removed.append(name)
            continue
        kept.append(line)
    if not removed:
        print("loadorder: no duplicate Thirsk plugins found to remove")
    else:
        print("loadorder: removed", ", ".join(removed))
    if KEEP_PLUGIN not in [l.strip() for l in kept if l.strip() and not l.strip().startswith("#")]:
        raise SystemExit(f"ERROR: {KEEP_PLUGIN} missing from load order")
    LOADORDER.write_text("\n".join(kept) + "\n", encoding="utf-8")
    return [l.strip() for l in kept if l.strip() and not l.strip().startswith("#")]


def fix_modlist() -> None:
    lines = MODLIST.read_text(encoding="utf-8", errors="replace").splitlines()
    out: list[str] = []
    changed = 0
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("+") or stripped.startswith("-"):
            name = stripped[1:].strip()
            if name in DISABLE_MODS and stripped.startswith("+"):
                out.append("-" + name)
                changed += 1
                continue
        out.append(line)
    MODLIST.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"modlist: disabled {changed} Thirsk mod(s)")


def sync_ini(plugins: list[str]) -> None:
    text = INI.read_text(encoding="utf-8", errors="replace")
    header = "[Game Files]"
    if header not in text:
        raise SystemExit("Morrowind.ini missing [Game Files]")
    before, _, after = text.partition(header)
    after_lines = after.splitlines(keepends=True)
    end = 0
    while end < len(after_lines):
        s = after_lines[end].strip()
        if s.startswith("[") and s.endswith("]"):
            break
        if s.startswith("GameFile") or s == "":
            end += 1
            continue
        break
    game_section = "".join(f"GameFile{i}={name}\n" for i, name in enumerate(plugins))
    INI.write_text(before + header + "\n" + game_section + "".join(after_lines[end:]), encoding="utf-8")
    print(f"Morrowind.ini: synced {len(plugins)} GameFile entries")


def main() -> int:
    for path in (LOADORDER, MODLIST, INI):
        if not path.exists():
            print(f"Missing: {path}", file=sys.stderr)
            return 1
        b = backup(path)
        print(f"backup: {b.name}")

    plugins = fix_loadorder()
    fix_modlist()
    sync_ini(plugins)
    print("Done. Restart MO2 (End Task if open) and verify Plugins tab.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
