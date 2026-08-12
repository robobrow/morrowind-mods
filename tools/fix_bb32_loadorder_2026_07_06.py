#!/usr/bin/env python3
"""Place Better Bodies.esp in body cluster; PlayableChildrenRaceCheck after LW CoM."""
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

BB_ESP = "Better Bodies.esp"
BB_ANCHOR_BEFORE = "BetterTRBodies.ESP"
PCR_ESP = "PlayableChildrenRaceCheck.esp"
PCR_AFTER = "LW CoM Patch.ESP"
DISABLE_MOD = "Better Bodies 3.0 Pluginless"


def backup(p: Path) -> None:
    shutil.copy2(p, p.with_suffix(p.suffix + f".{STAMP}_before_bb32_fix"))
    print(f"backup: {p.name}")


def load_plugins() -> list[str]:
    out: list[str] = []
    for line in LOADORDER.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            out.append(s)
    return out


def place_after(plugins: list[str], name: str, after: str) -> list[str]:
    if name not in plugins:
        plugins.append(name)
    plugins = [p for p in plugins if p != name]
    if after not in plugins:
        raise SystemExit(f"missing anchor: {after}")
    plugins.insert(plugins.index(after) + 1, name)
    return plugins


def place_before(plugins: list[str], name: str, before: str) -> list[str]:
    if name not in plugins:
        plugins.append(name)
    plugins = [p for p in plugins if p != name]
    if before not in plugins:
        raise SystemExit(f"missing anchor: {before}")
    plugins.insert(plugins.index(before), name)
    return plugins


def fix_modlist() -> None:
    lines = MODLIST.read_text(encoding="utf-8", errors="replace").splitlines()
    out: list[str] = []
    for line in lines:
        s = line.strip()
        if s == "+" + DISABLE_MOD:
            out.append("-" + DISABLE_MOD)
            continue
        out.append(line)
    MODLIST.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"modlist: disabled {DISABLE_MOD}")


def sync_ini(plugins: list[str]) -> None:
    text = INI.read_text(encoding="utf-8", errors="replace")
    header = "[Game Files]"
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
    INI.write_text(
        before + header + "\n" + "".join(f"GameFile{i}={n}\n" for i, n in enumerate(plugins)) + "".join(after_lines[end:]),
        encoding="utf-8",
    )
    print(f"Morrowind.ini: synced {len(plugins)} plugins")


def main() -> int:
    for p in (LOADORDER, MODLIST, INI):
        if not p.exists():
            print(f"missing {p}", file=sys.stderr)
            return 1
        backup(p)

    plugins = load_plugins()
    plugins = place_before(plugins, BB_ESP, BB_ANCHOR_BEFORE)
    plugins = place_after(plugins, PCR_ESP, PCR_AFTER)
    LOADORDER.write_text("\n".join(plugins) + "\n", encoding="utf-8")
    print(f"loadorder: {BB_ESP} -> before {BB_ANCHOR_BEFORE}")
    print(f"loadorder: {PCR_ESP} -> after {PCR_AFTER}")
    fix_modlist()
    sync_ini(plugins)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
