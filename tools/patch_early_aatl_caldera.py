#!/usr/bin/env python3
"""Pass 1/3 — AATL early artifacts before Caldera hub.

Moves AATL alternate ESPs to after Indoril Glass, before DD_Caldera_Expansion.
Apply: python tools/patch_early_aatl_caldera.py
Then:  python tools/apply_profile_loadorder.py --source loadorder.txt.{stamp}
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from early_framework_lib import (
    AATL_EARLY_BLOCK,
    PASS12_HARD_RULES,
    PROFILE,
    idx_of,
    insert_block_before,
    load_plugins,
    positions,
    validate_rules,
    write_mo2_loadorder,
)

REPORT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\EARLY_AATL_CALDERA_2026_07_03.txt")

HARD_RULES = PASS12_HARD_RULES + [
    ("AATL before DD Caldera", "AATL Alternate Oblivionesque Chillrend.ESP", "DD_Caldera_Expansion.esp"),
    ("AATL before Caldera.esp", "AATL_Playable_Classes.ESP", "Caldera.esp"),
    ("AATL before tw_cloud", "AATL_Playable_Classes.ESP", "tw_cloud_storage.esp"),
]


def patch(plugins: list[str]) -> list[str]:
    before = {n.lower() for n in AATL_EARLY_BLOCK if idx_of(plugins, n) is not None}
    if len(before) != len(AATL_EARLY_BLOCK):
        missing = set(n.lower() for n in AATL_EARLY_BLOCK) - before
        raise ValueError(f"AATL block incomplete; missing: {sorted(missing)}")
    insert_block_before(plugins, AATL_EARLY_BLOCK, "DD_Caldera_Expansion.esp")
    return [
        f"AATL early block ({len(AATL_EARLY_BLOCK)} ESPs) -> before DD_Caldera_Expansion.esp",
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
        "Indoril Glass Armor.ESP",
        "AATL Alternate Oblivionesque Chillrend.ESP",
        "AATL_Playable_Classes.ESP",
        "DD_Caldera_Expansion.esp",
        "Caldera.esp",
        "Caldera Well.ESP",
        "tw_cloud_storage.esp",
    ]
    pos = positions(plugins, watch)
    lines = [
        f"Early framework pass 1/3 — AATL before Caldera — {stamp}",
        f"Source: {source.name}",
        "",
        "Moves:",
        *[f"  - {c}" for c in changes],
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
