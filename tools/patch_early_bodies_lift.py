#!/usr/bin/env python3
"""Pass 2/3 — Body/armor/unique gear before Ebonheart hub.

Moves Better Bodies through Psy IMI uniques to immediately before tw_cloud_storage.esp.
Shipyards, Crown of Urshilaku, ESO Shimmerene stay in place.

Run after patch_early_aatl_caldera.py (or on live if pass 1 already applied).
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from early_framework_lib import (
    PASS12_HARD_RULES,
    BODIES_GEAR_BLOCK,
    PROFILE,
    idx_of,
    insert_block_before,
    load_plugins,
    positions,
    validate_rules,
    write_mo2_loadorder,
)

REPORT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\EARLY_BODIES_LIFT_2026_07_03.txt")

HARD_RULES = PASS12_HARD_RULES + [
    ("Bodies before tw_cloud", "Better Bodies.esp", "tw_cloud_storage.esp"),
    ("Psy uniques before tw_cloud", "Psy_IronMeshImprove_Uniques_E.esp", "tw_cloud_storage.esp"),
    ("Bodies before Ebonheart Underworks", "Better Bodies.esp", "Ebonheart_Underworks.esp"),
    ("AATL before bodies", "AATL_Playable_Classes.ESP", "Better Bodies.esp"),
    ("Shipyards after bodies (unchanged anchor)", "Better Bodies.esp", "Shipyards of Vvardenfell.esp"),
]


def patch(plugins: list[str]) -> list[str]:
    before = {n.lower() for n in BODIES_GEAR_BLOCK if idx_of(plugins, n) is not None}
    if len(before) != len(BODIES_GEAR_BLOCK):
        missing = set(n.lower() for n in BODIES_GEAR_BLOCK) - before
        raise ValueError(f"Bodies block incomplete; missing: {sorted(missing)}")
    insert_block_before(plugins, BODIES_GEAR_BLOCK, "tw_cloud_storage.esp")
    return [
        f"Bodies/gear block ({len(BODIES_GEAR_BLOCK)} ESPs) -> before tw_cloud_storage.esp",
    ]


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
        "AATL_Playable_Classes.ESP",
        "Caldera.esp",
        "Better Bodies.esp",
        "Psy_IronMeshImprove_Uniques_E.esp",
        "tw_cloud_storage.esp",
        "Ebonheart_Underworks.esp",
        "Shipyards of Vvardenfell.esp",
        "DM_CrownOfUrshilaku.ESP",
    ]
    pos = positions(plugins, watch)
    lines = [
        f"Early framework pass 2/3 — bodies lift — {stamp}",
        f"Source: {source.name}",
        "",
        "Moves:",
        *[f"  - {c}" for c in changes],
        "",
        "Left in place: Shipyards, DM_CrownOfUrshilaku, ESO Shimmerene Soiree",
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
