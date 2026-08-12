#!/usr/bin/env python3
"""Audit Doors of Oblivion block vs mlox_user_suggested + readmes."""
from __future__ import annotations

from pathlib import Path

LOADORDER = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt.2026_07_03_02_21_47"
)

RULES: list[tuple[str, str, str]] = [
    ("The Doors of Oblivion 1.4.esp", "Doors of Oblivion+TOTSP Patch.esp", "mlox DoO block"),
    ("The Doors of Oblivion 1.4.esp", "The Devil's Doorstep.ESP", "DoO before satellites"),
    ("The Doors of Oblivion 1.4.esp", "Julan and DoO patch.ESP", "Julan DoO readme"),
    ("KS_Julan_Ashlander Companion_3.0_beta.esp", "Julan and DoO patch.ESP", "Julan DoO readme"),
    ("Daedric Shrine Overhaul FULL.esp", "The Sanguine Rose.ESP", "DSO before Sanguine"),
    ("The Devil's Doorstep.ESP", "The Sanguine Rose.ESP", "Devil before Sanguine"),
    ("Daedric Shrine Overhaul FULL.esp", "IO - Fires of Orc Patch for DSO.ESP", "DSO Fires patch"),
    ("The Doors of Oblivion 1.4.esp", "The Doors of Oblivion 1.4 - Script Fix.esp", "script fix"),
    ("The Doors of Oblivion 1.4.esp", "Sorrow Heart of Tel Fyr Doors of Oblivion 1.4 patch.ESP", "Sorrow+DoO"),
    (
        "Uvirith's Legacy 3.53 Sorrow heart of tel fyr patch.ESP",
        "Sorrow Heart of Tel Fyr Doors of Oblivion 1.4 patch.ESP",
        "UL Sorrow before Sorrow+DoO",
    ),
    ("Doors of Oblivion+TOTSP Patch.esp", "The Devil's Doorstep.ESP", "TOTSP patch before related quests"),
]


def main() -> None:
    plugins = [
        l.strip()
        for l in LOADORDER.read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.startswith("#")
    ]
    idx = {p: i for i, p in enumerate(plugins)}
    fails: list[str] = []
    for before, after, label in RULES:
        bi, ai = idx.get(before), idx.get(after)
        if bi is None or ai is None:
            print(f"SKIP ({label}): missing plugin")
            continue
        if bi < ai:
            print(f"OK ({label}): {before} #{bi+1} < {after} #{ai+1}")
        else:
            msg = f"FAIL ({label}): {before} #{bi+1} should be BEFORE {after} #{ai+1}"
            print(msg)
            fails.append(msg)
    print(f"\nFAIL: {len(fails)}")
    keys = [
        "The Imperial Dwemer Society.ESP",
        "Expansions Integrated - Fewer BM Creatures.esp",
        "The Doors of Oblivion 1.4.esp",
        "Doors of Oblivion+TOTSP Patch.esp",
        "Julan and DoO patch.ESP",
        "Daedric Shrine Overhaul FULL.esp",
        "The Sanguine Rose.ESP",
        "Sorrow Heart of Tel Fyr Doors of Oblivion 1.4 patch.ESP",
        "The Doors of Oblivion 1.4 - Script Fix.esp",
    ]
    print("\nKey positions:")
    for k in keys:
        if k in idx:
            print(f"  #{idx[k]+1:3d} {k}")


if __name__ == "__main__":
    main()
