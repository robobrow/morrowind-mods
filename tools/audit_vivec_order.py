#!/usr/bin/env python3
"""Audit Vivec + Suran blocks vs mlox_user_suggested and ecosystem docs."""
from __future__ import annotations

from pathlib import Path

LOADORDER = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt.2026_07_03_02_21_47"
)

RULES: list[tuple[str, str, str]] = [
    ("Vivec Docks.esp", "Bustling Vivec.ESP", "Vivec harbor"),
    ("Vivec_Lighthouse.ESP", "Vivec Lighthouse Questline.esp", "Lighthouse readme"),
    ("The Waters of His Glory.ESP", "Passage of Prayers - Full.ESP", "aqueduct then High Fane"),
    ("SecretsOfTheCrystalCity.esp", "Library of Vivec Overhaul - Full.esp", "Library quest fix"),
    (
        "Library of Vivec Overhaul - Full.esp",
        "Library of Vivec Overhaul - Full - Dialogue Fix.esp",
        "dialogue fix patch",
    ),
    ("Great Seawall of Vivec.ESP", "OAAB_Saplings Great Seawall of Vivec patch.esp", "seawall patch"),
    ("WhiteSuran2_MD_Edition.esp", "Suran Fix - White Suran Version.ESP", "Suran block"),
    ("Suran Fix - White Suran Version.ESP", "GreymarchDawn.ESP", "Suran block"),
    ("GreymarchDawn.ESP", "Suran - Oran Manor Gardens - TR.ESP", "Suran gardens"),
    ("Snug Suran - Oran Manor Upgrade.ESP", "Temple Master.ESP", "Suran block"),
    ("Temple Master.ESP", "Temple Master_Bell Towers_WS2 Patch.ESP", "Temple patch"),
    ("WhiteSuran2_MD_Edition.esp", "Temple Master_Bell Towers_WS2 Patch.ESP", "WS before temple"),
    ("RPNR_Skywind_Style_Arena.esp", "RoaringArena.ESP", "arena stack"),
    ("RoaringArena.ESP", "RoaringArena_MWSE.ESP", "arena MWSE addon"),
]


def main() -> None:
    plugins = [
        l.strip()
        for l in LOADORDER.read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.startswith("#")
    ]
    idx = {p: i for i, p in enumerate(plugins)}
    fails: list[str] = []
    print("=== VIVEC + SURAN ORDER AUDIT ===\n")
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
        "Vivec Docks.esp",
        "Bustling Vivec.ESP",
        "Passage of Prayers - Full.ESP",
        "The Waters of His Glory.ESP",
        "Great Seawall of Vivec.ESP",
        "SecretsOfTheCrystalCity.esp",
        "Library of Vivec Overhaul - Full.esp",
        "WhiteSuran2_MD_Edition.esp",
        "Temple Master.ESP",
        "Concept art palace.esp",
    ]
    print("\nKey positions:")
    for k in keys:
        if k in idx:
            print(f"  #{idx[k]+1:3d} {k}")


if __name__ == "__main__":
    main()
