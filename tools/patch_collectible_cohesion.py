#!/usr/bin/env python3
"""Collectible / shrine cohesion pass (Shinies LL, books, UL Creeper, combat UI).

1. luxurious luminescence + interesting urns immediately after Shinies.
2. Book cluster: book-jackets -> UL_BookJackets -> Daggerfall -> LastVoyage -> ThreeSeasons.
3. CREEPING -> Tel Uvirith / UL band (Creeper merchant).
4. Gull Racer -> after CliffracerCounter.
5. RealTimeBlocking -> MWSE combat/UI after Trays Itemized-no cells.
6. Ring of Surroundings -> before R3 - Races only (RRR neighbor).
7. Nar's Restore Health Shrine -> after Shrine_Overhaul_Graphics.

Apply: python tools/patch_collectible_cohesion.py
       python tools/apply_profile_loadorder.py --source loadorder.txt.{stamp}
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from early_framework_lib import (
    BASE_HARD_RULES,
    PROFILE,
    insert_block_after,
    load_plugins,
    positions,
    validate_rules,
    write_mo2_loadorder,
)

REPORT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\COLLECTIBLE_COHESION_2026_07_03.txt")

SHINIES_STACK = [
    "Hidden Grotto Loot.ESP",
    "Hidden Sea Loot.ESP",
    "Shinies.ESP",
    "luxurious luminescence.esp",
    "interesting urns.ESP",
]

BOOK_CLUSTER = [
    "Candles_R_US.ESP",
    "book-jackets.esp",
    "UL_BookJackets_Add-on.esp",
    "Daggerfall Collection Ver 1.1.esp",
    "LastVoyageBook.ESP",
    "ThreeSeasonsofMorrowind_Mod.ESP",
]

HARD_RULES = list(BASE_HARD_RULES) + [
    ("Shinies before luxurious luminescence", "Shinies.ESP", "luxurious luminescence.esp"),
    ("Luxurious LL before IO Imperials", "luxurious luminescence.esp", "IO - Imperials.ESP"),
    ("Shinies before IO Imperials", "Shinies.ESP", "IO - Imperials.ESP"),
    ("Luxurious LL before interesting urns", "luxurious luminescence.esp", "interesting urns.ESP"),
    ("book-jackets before UL BookJackets", "book-jackets.esp", "UL_BookJackets_Add-on.esp"),
    ("UL BookJackets before Daggerfall", "UL_BookJackets_Add-on.esp", "Daggerfall Collection Ver 1.1.esp"),
    ("Daggerfall before LastVoyage", "Daggerfall Collection Ver 1.1.esp", "LastVoyageBook.ESP"),
    ("LastVoyage before ThreeSeasons", "LastVoyageBook.ESP", "ThreeSeasonsofMorrowind_Mod.ESP"),
    ("UL script fix before CREEPING", "Uvirith's Legacy_3.53 - Script Fix.esp", "CREEPING - A Very Simple Underhaul.ESP"),
    ("CREEPING before Archmagister Abode", "CREEPING - A Very Simple Underhaul.ESP", "The Archmagister's Abode.ESP"),
    ("CliffracerCounter before Gull Racer", "CliffracerCounter.ESP", "Gull Racer.ESP"),
    ("Gull Racer before Close Inspection", "Gull Racer.ESP", "Close Inspection.esp"),
    ("Trays before RealTimeBlocking", "Trays Itemized-no cells.ESP", "RealTimeBlocking.ESP"),
    ("RealTimeBlocking before Better Clothes", "RealTimeBlocking.ESP", "Better Clothes Complete.ESP"),
    ("Shrine graphics before Nar Restore", "Shrine_Overhaul_Graphics.ESP", "Nar's Restore Health Shrine Option.esp"),
    ("Complete LAM before Nar Restore", "Complete Lusty Argonian Maid.ESP", "Nar's Restore Health Shrine Option.esp"),
    ("Ring before R3 races", "Ring of Surroundings - 100% chameleon.ESP", "R3 - Races only.esp"),
    ("Tools before R3 Core", "Tools of the Secret Master.esp", "R3 - Core - no pickpocket.esp"),
    ("Marbles resource before world", "LPFR_Marbles_Resource.ESP", "LPFR_Marbles of Morrowind_V1.ESP"),
    ("Find Jiub before Tools", "Find Jiub.ESP", "Tools of the Secret Master.esp"),
    ("Tools before Key Mod", "Tools of the Secret Master.esp", "The Key Mod.esp"),
]


def patch(plugins: list[str]) -> list[str]:
    changes: list[str] = []

    insert_block_after(plugins, ["CREEPING - A Very Simple Underhaul.ESP"], "Uvirith's Legacy_3.53 - Script Fix.esp")
    changes.append("CREEPING -> after Uvirith's Legacy Script Fix (Tel Uvirith / UL band)")

    insert_block_after(plugins, ["RealTimeBlocking.ESP"], "Trays Itemized-no cells.ESP")
    changes.append("RealTimeBlocking -> after Trays Itemized-no cells (MWSE combat/UI)")

    insert_block_after(plugins, ["Gull Racer.ESP"], "CliffracerCounter.ESP")
    changes.append("Gull Racer -> after CliffracerCounter")

    insert_block_after(plugins, SHINIES_STACK, "Lustrous Pearls.ESP")
    changes.append(f"Shinies stack ({len(SHINIES_STACK)}) -> after Lustrous Pearls (LL + urns after Shinies)")

    insert_block_after(plugins, BOOK_CLUSTER, "correctUV Ore Replacer_respawning.esp")
    changes.append(f"Book cluster ({len(BOOK_CLUSTER)}) -> after correctUV Ore Replacer")

    insert_block_after(plugins, ["Ring of Surroundings - 100% chameleon.ESP"], "Nine-holes - Ald-ruhn, The Rat In The Pot.esp")
    changes.append("Ring of Surroundings -> before R3 - Races only (RRR neighbor)")

    insert_block_after(plugins, ["Nar's Restore Health Shrine Option.esp"], "Shrine_Overhaul_Graphics.ESP")
    changes.append("Nar's Restore Health Shrine -> after Shrine_Overhaul_Graphics")

    return changes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=PROFILE / "loadorder.txt")
    args = parser.parse_args()
    source = args.source if args.source.is_absolute() else PROFILE / args.source

    plugins = load_plugins(source)
    changes = patch(plugins)
    ok, bad = validate_rules(plugins, HARD_RULES)
    if bad:
        for b in bad:
            print(" ", b, file=sys.stderr)
        return 1

    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    out = PROFILE / f"loadorder.txt.{stamp}"
    write_mo2_loadorder(out, plugins)

    watch = [
        "Uvirith's Legacy_3.53 - Script Fix.esp",
        "CREEPING - A Very Simple Underhaul.ESP",
        "Trays Itemized-no cells.ESP",
        "RealTimeBlocking.ESP",
        "CliffracerCounter.ESP",
        "Gull Racer.ESP",
        "Lustrous Pearls.ESP",
        "Shinies.ESP",
        "luxurious luminescence.esp",
        "interesting urns.ESP",
        "IO - Imperials.ESP",
        "book-jackets.esp",
        "UL_BookJackets_Add-on.esp",
        "Daggerfall Collection Ver 1.1.esp",
        "Shrine_Overhaul_Graphics.ESP",
        "Nar's Restore Health Shrine Option.esp",
        "Ring of Surroundings - 100% chameleon.ESP",
        "R3 - Races only.esp",
    ]
    pos = positions(plugins, watch)
    lines = [
        f"Collectible / shrine cohesion — {stamp}",
        f"Source: {source.name}",
        "",
        "Moves:",
        *[f"  - {c}" for c in changes],
        "",
        "Left in place: Blue Kanet / Bountiful (Balmora OLOB chain); AATL_Data late split.",
        "",
        "Key positions:",
        *[f"  #{pos[n]} {n}" for n in watch if n in pos],
        "",
        "Validation:",
        *ok,
    ]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Wrote {out.name}")
    for c in changes:
        print(f"  {c}")
    for n in watch:
        if n in pos:
            print(f"  #{pos[n]} {n}")
    print(f"Report: {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
