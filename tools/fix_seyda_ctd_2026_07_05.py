#!/usr/bin/env python3
"""Fix Seyda Neen instant CTD — CoM/LGNPC load-order conflict.

LW CoM Patch.ESP must load AFTER LGNPC_SeydaNeen.esp (and its Entertainers patch).
It was at ~583 while LGNPC_SeydaNeen is ~723, so LGNPC was undoing child moves/renames.

Also disables PlayableChildrenRaceCheck.esp (optional bodypart layer; test without it).
"""
from __future__ import annotations

import shutil
import sys
from datetime import datetime
from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
LOADORDER = PROFILE / "loadorder.txt"
INI = PROFILE / "Morrowind.ini"
STAMP = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")

MOVE_PLUGIN = "LW CoM Patch.ESP"
ANCHOR_AFTER = "Improved Inns Expanded - LGNPC Seyda Neen - Entertainers.ESP"
DISABLE_PLUGINS = {"PlayableChildrenRaceCheck.esp"}


def backup(path: Path) -> None:
    dest = path.with_suffix(path.suffix + f".{STAMP}_before_seyda_fix")
    shutil.copy2(path, dest)
    print(f"backup: {dest.name}")


def fix_loadorder() -> list[str]:
    lines = LOADORDER.read_text(encoding="utf-8", errors="replace").splitlines()
    plugins: list[str] = []
    for line in lines:
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s in DISABLE_PLUGINS:
            print(f"loadorder: disabled {s}")
            continue
        if s == MOVE_PLUGIN:
            continue
        plugins.append(s)

    if MOVE_PLUGIN not in [p for p in plugins]:
        pass  # removed above
    if ANCHOR_AFTER not in plugins:
        raise SystemExit(f"ERROR: anchor plugin missing: {ANCHOR_AFTER}")
    if MOVE_PLUGIN not in (
        LOADORDER.read_text(encoding="utf-8", errors="replace")
    ):
        raise SystemExit(f"ERROR: {MOVE_PLUGIN} was not in load order")

    idx = plugins.index(ANCHOR_AFTER) + 1
    plugins.insert(idx, MOVE_PLUGIN)
    print(f"loadorder: moved {MOVE_PLUGIN} to position {idx + 1} (after {ANCHOR_AFTER})")

    LOADORDER.write_text("\n".join(plugins) + "\n", encoding="utf-8")
    return plugins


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
    for path in (LOADORDER, INI):
        if not path.exists():
            print(f"Missing: {path}", file=sys.stderr)
            return 1
        backup(path)

    plugins = fix_loadorder()
    sync_ini(plugins)
    print("Done. End Task MO2 if open, reopen, test Seyda Neen.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
