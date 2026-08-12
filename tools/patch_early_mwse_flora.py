#!/usr/bin/env python3
"""Pass 3/3 — MWSE partial early lift + flora visual band.

MWSE early block -> after Tribunal Rebalance, before Better Clothes.
Flora visual band -> after Indoril Glass, before AATL / Caldera.

Excludes gnisis insert (Concept Gnisis / EE patch / Mamaea), mwse_Containers,
casino/chalk/MTC tail — those stay anchored.

Run after patch_early_bodies_lift.py.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from early_framework_lib import (
    BASE_HARD_RULES,
    FLORA_VISUAL_BLOCK,
    MWSE_EARLY_BLOCK,
    PROFILE,
    idx_of,
    idx_of,
    insert_block_before,
    load_plugins,
    positions,
    validate_rules,
    write_mo2_loadorder,
)

REPORT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\EARLY_MWSE_FLORA_2026_07_03.txt")

HARD_RULES = BASE_HARD_RULES + [
    ("MWSE early after Tribunal Rebalance", "Tribunal Rebalance.ESP", "Magicka Expanded.ESP"),
    ("MWSE early before Better Clothes", "Trays Itemized-no cells.ESP", "Better Clothes Complete.ESP"),
    ("Flora visual after Indoril", "Indoril Glass Armor.ESP", "Flora Glow.esp"),
    ("Flora visual before AATL", "OAAB_cephalopod armor patch.ESP", "AATL Alternate Oblivionesque Chillrend.ESP"),
    ("Flora visual before Caldera", "Flora Glow.esp", "DD_Caldera_Expansion.esp"),
    ("AATL before DD Caldera", "AATL Alternate Oblivionesque Chillrend.ESP", "DD_Caldera_Expansion.esp"),
    ("Bodies before tw_cloud", "Better Bodies.esp", "tw_cloud_storage.esp"),
]


def patch(plugins: list[str]) -> list[str]:
    changes: list[str] = []
    mwse_before = {n.lower() for n in MWSE_EARLY_BLOCK if idx_of(plugins, n) is not None}
    if len(mwse_before) != len(MWSE_EARLY_BLOCK):
        missing = set(n.lower() for n in MWSE_EARLY_BLOCK) - mwse_before
        raise ValueError(f"MWSE early block incomplete; missing: {sorted(missing)}")
    insert_block_before(plugins, MWSE_EARLY_BLOCK, "Better Clothes Complete.ESP")
    changes.append(
        f"MWSE early block ({len(MWSE_EARLY_BLOCK)} ESPs) -> after Tribunal Rebalance / before Better Clothes"
    )

    flora_before = {n.lower() for n in FLORA_VISUAL_BLOCK if idx_of(plugins, n) is not None}
    if len(flora_before) != len(FLORA_VISUAL_BLOCK):
        missing = set(n.lower() for n in FLORA_VISUAL_BLOCK) - flora_before
        raise ValueError(f"Flora visual block incomplete; missing: {sorted(missing)}")
    insert_block_before(plugins, FLORA_VISUAL_BLOCK, "AATL Alternate Oblivionesque Chillrend.ESP")
    changes.append(
        f"Flora visual block ({len(FLORA_VISUAL_BLOCK)} ESPs) -> after Indoril Glass / before AATL"
    )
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
        "Tribunal Rebalance.ESP",
        "Magicka Expanded.ESP",
        "Ashfall.esp",
        "Improved Inns Expanded.esp",
        "FloraAndFauna.ESP",
        "Trays Itemized-no cells.ESP",
        "Better Clothes Complete.ESP",
        "Indoril Glass Armor.ESP",
        "Flora Glow.esp",
        "Creatures and Critters.ESP",
        "AATL Alternate Oblivionesque Chillrend.ESP",
        "DD_Caldera_Expansion.esp",
        "Caldera Well.ESP",
        "Better Bodies.esp",
        "Concept art Gnisis - Lightweight.ESP",
        "Mamaea Awakened.ESP",
        "mwse_Containers.esp",
        "Chalk30-Base.esp",
        "Secret_Master_Alchemy.ESP",
        "MTC.esp",
    ]
    pos = positions(plugins, watch)
    lines = [
        f"Early framework pass 3/3 — MWSE early + flora visual — {stamp}",
        f"Source: {source.name}",
        "",
        "Moves:",
        *[f"  - {c}" for c in changes],
        "",
        "Anchored (not moved): Concept Gnisis / EE patch / Mamaea; mwse_Containers;",
        "  Chalk/casino/ingredients/MTC tail; Julan Ashfall patch.",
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
