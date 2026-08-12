#!/usr/bin/env python3
"""Tighten load order: new-mod conflict pass (minimal moves only)."""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

LO = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt")

# Plugins to remove (dead patch — RR Holamayan mod disabled in left panel)
REMOVE = {
    "Holidays Across Tamriel - Vvardenfell - RR Holamayan mod.esp",
}

# Relocate: (plugin, insert_after_anchor)
MOVES = [
    ("DM_AyleidRemnants.ESP", "Uncharted Artifacts.esp"),
    ("Indoril Glass Armor.ESP", "Glowing_Mines.ESP"),
]


def load_plugins(path: Path) -> list[str]:
    return [
        ln.strip()
        for ln in path.read_text(encoding="utf-8", errors="replace").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]


def remove_plugin(plugins: list[str], name: str) -> list[str]:
    t = name.lower()
    return [p for p in plugins if p.lower() != t]


def move_after(plugins: list[str], plugin: str, anchor: str) -> list[str]:
    plugins = remove_plugin(plugins, plugin)
    out: list[str] = []
    moved = False
    a = anchor.lower()
    p = plugin
    for item in plugins:
        out.append(item)
        if item.lower() == a:
            out.append(p)
            moved = True
    if not moved:
        raise SystemExit(f"Move failed: {plugin!r} after {anchor!r}")
    return out


def main() -> int:
    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    shutil.copy2(LO, LO.parent / f"loadorder.txt.{stamp}_before_tighten")

    plugins = load_plugins(LO)
    for r in REMOVE:
        plugins = remove_plugin(plugins, r)

    for plugin, anchor in MOVES:
        plugins = move_after(plugins, plugin, anchor)

    LO.write_text("\n".join(plugins) + "\n", encoding="utf-8")
    print(f"Wrote {LO} ({len(plugins)} plugins)")
    for plugin, anchor in MOVES:
        i = next(j for j, x in enumerate(plugins) if x.lower() == plugin.lower())
        print(f"  {plugin} @ {i + 1} (after {anchor})")
    for r in REMOVE:
        print(f"  Removed: {r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
