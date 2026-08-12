#!/usr/bin/env python3
"""Audit Balmora / OLOB block against modlist + bs files."""
from __future__ import annotations

from pathlib import Path

POINTER = Path(
    r"c:\Games\Steam\steamapps\common\Morrowind\bs files\LOADORDER_LATEST_BACKUP.txt"
)
LOADORDER = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado"
) / POINTER.read_text(encoding="utf-8").splitlines()[0].strip()

RULES: list[tuple[str, str, str, str]] = [
    ("StMerisRest.ESP", "St Meris Rest - Luce Edition.ESP", "hard", "St Meris before Luce OLOB patch"),
    ("Odai - Lifeblood of Balmora.esp", "CoM - OLOB Patch.ESP", "hard", "OLOB base before CoM patch"),
    ("Odai - Lifeblood of Balmora.esp", "Ashlander Traders Remastered.esp", "hard", "OLOB before Ashlander Traders OLOB patch"),
    ("Blue Kanet.ESP", "Bountiful_Blue_Kanet.ESP", "soft", "Blue Kanet pair"),
    ("BalmoraGravemarket.ESP", "Balmora Gravemarket.ESP", "hard", "Gravemarket base before OLOB relocation"),
    ("Balmora Gravemarket.ESP", "Julan and Balmora Gravemarket.ESP", "hard", "Gravemarket before Julan patch"),
    ("OLOB - Even Seedier Eight Plates.ESP", "OLOB - Patch for Purists.esp", "hard", "Even Seedier OLOB before PfP"),
    ("Odai - Lifeblood of Balmora.esp", "Immersive Morrowind.ESP", "hard", "OLOB before Immersive Morrowind patch"),
    ("va_forgottenwastes.ESP", "Balmora Guilds Expanded.ESP", "hard", "Forgotten Wastes before BGE"),
    ("Balmora Guilds Expanded.ESP", "South Wall - Thieves Guild Hideout.esp", "hard", "BGE before South Wall"),
    ("South Wall - Thieves Guild Hideout.esp", "Balmora Bathhouse 1.03.esp", "hard", "South Wall before Bathhouse"),
    ("Balmora Bathhouse 1.03.esp", "BoV_OLoB Patch.esp", "hard", "Bathhouse before BoV OLOB patch"),
    ("Balmora Bathhouse 1.03.esp", "odai-boat-service.ESP", "soft", "Bathhouse before boat (mlox)"),
    ("Balmora Guilds Expanded.ESP", "Balmora Guilds Expanded - Script Fix.esp", "hard", "BGE before script fix"),
    ("Odai - Lifeblood of Balmora.esp", "Odai River Upper Overhaul.esp", "soft", "OLOB before Odai River Overhaul"),
    ("BoV.esm", "BoV_OLoB Patch.esp", "hard", "BoV esm before BoV OLOB patch"),
    ("Odai - Lifeblood of Balmora.esp", "BoV_OLoB Patch.esp", "hard", "OLOB before BoV OLOB patch"),
]

DISABLE_IF_PRESENT = [
    ("Even Seedier Eight Plates.ESP", "standalone — use OLOB - Even Seedier Eight Plates.ESP"),
    ("BalmoraHighTownBell.ESP", "superseded by Balmora High Town Bell.ESP (OLOB Patches)"),
    ("South Wall_TG_Hideout.esp", "superseded by South Wall - Thieves Guild Hideout.esp (OLOB Patches)"),
]

MISSING_EXPECTED = [
    ("BalmoraGravemarket.ESP", "base Gravemarket — enable in MO2 if absent"),
    ("OLOB - Even Seedier Eight Plates.ESP", "OLOB Eight Plates patch — enable instead of standalone"),
]

BLOCK_ORDER = [
    "StMerisRest.ESP",
    "St Meris Rest - Luce Edition.ESP",
    "Odai - Lifeblood of Balmora.esp",
    "CoM - OLOB Patch.ESP",
    "Ashlander Traders Remastered.esp",
    "Blue Kanet.ESP",
    "Bountiful_Blue_Kanet.ESP",
    "BalmoraGravemarket.ESP",
    "Balmora Gravemarket.ESP",
    "Julan and Balmora Gravemarket.ESP",
    "OLOB - Even Seedier Eight Plates.ESP",
    "Immersive Morrowind.ESP",
    "OLOB - Patch for Purists.esp",
    "va_forgottenwastes.ESP",
    "Balmora Guilds Expanded.ESP",
    "Balmora Guilds Expanded - Script Fix.esp",
    "South Wall - Thieves Guild Hideout.esp",
    "Balmora Bathhouse 1.03.esp",
    "BoV_OLoB Patch.esp",
    "CaiusHome.ESP",
    "odai-boat-service.ESP",
    "Balmora High Town Bell.ESP",
    "GildergreenOfBalmora.esp",
    "Joanna, better clothier in balmora.ESP",
    "Moriel_Balmora_Apartment.ESP",
    "Balmora Wells.ESP",
    "Vvardenfell Ablutions Addon - Eight Plates.ESP",
    "ST_Upholstery_and_Furniture_Resource.esp",
    "Odai River Upper Overhaul.esp",
]


def main() -> None:
    plugins = [
        ln.strip()
        for ln in LOADORDER.read_text(encoding="utf-8", errors="replace").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]
    idx = {p.lower(): i for i, p in enumerate(plugins)}
    fails = 0
    warns = 0
    oks = 0

    print("=== BALMORA / OLOB AUDIT ===\n")

    for before, after, kind, label in RULES:
        bi = idx.get(before.lower())
        ai = idx.get(after.lower())
        if bi is None or ai is None:
            continue
        if bi < ai:
            print(f"OK {kind.upper()} ({label}): {before} #{bi+1} < {after} #{ai+1}")
            oks += 1
        else:
            tag = "FAIL" if kind == "hard" else "WARN"
            print(f"{tag} {kind.upper()} ({label}): {before} #{bi+1} > {after} #{ai+1}")
            if kind == "hard":
                fails += 1
            else:
                warns += 1

    print("\n--- DISABLE / SUPERSEDED ---")
    for name, note in DISABLE_IF_PRESENT:
        if name.lower() in idx:
            print(f"BAD: {name} still loaded (#{idx[name.lower()]+1}) — {note}")
            fails += 1
        else:
            print(f"OK (not in loadorder): {name}")

    print("\n--- EXPECTED PLUGINS ---")
    for name, note in MISSING_EXPECTED:
        if name.lower() in idx:
            print(f"OK: {name} #{idx[name.lower()]+1}")
        else:
            print(f"WARN: missing {name} — {note}")
            warns += 1

    print("\n--- BLOCK CONTIGUITY (modlist-style cluster) ---")
    present = [p for p in BLOCK_ORDER if p.lower() in idx]
    if len(present) < 2:
        print("WARN: too few Balmora plugins to check contiguity")
    else:
        positions = [idx[p.lower()] for p in present]
        span = max(positions) - min(positions) + 1
        contiguous = span == len(present)
        if contiguous:
            print(f"OK: {len(present)} plugins contiguous #{min(positions)+1}–#{max(positions)+1}")
            oks += 1
        else:
            print(
                f"WARN: {len(present)} plugins span #{min(positions)+1}–#{max(positions)+1} "
                f"({span} lines — gaps present)"
            )
            warns += 1
        inversions = 0
        for i in range(len(present) - 1):
            a, b = present[i], present[i + 1]
            if idx[a.lower()] > idx[b.lower()]:
                print(f"  INVERTED: {a} after {b}")
                inversions += 1
        if inversions:
            warns += inversions
        elif contiguous:
            print("OK: internal block order matches modlist template")

    print(f"\nSUMMARY: {oks} OK, {fails} FAIL, {warns} SOFT WARN")


if __name__ == "__main__":
    main()
