#!/usr/bin/env python3
"""Move LGNPC_TelUvirith.esp immediately before LGNPC_PaxRedoran.esp.

Satisfies mlox: TelUvirith before Pax; Pax readme: Pax after other LGNPC.
Preserves: Pax before Uvirith's Legacy (Uvirith cell preservation).

Apply: python tools/patch_lgnpc_teluvirith_pax.py
       python tools/apply_profile_loadorder.py --source loadorder.txt.{stamp}
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from early_framework_lib import (
    BASE_HARD_RULES,
    PROFILE,
    insert_block_before,
    load_plugins,
    positions,
    validate_rules,
    write_mo2_loadorder,
)

REPORT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\LGNPC_TELUVIRITH_PAX_2026_07_03.txt")

HARD_RULES = list(BASE_HARD_RULES) + [
    ("TelUvirith before PaxRedoran", "LGNPC_TelUvirith.esp", "LGNPC_PaxRedoran.esp"),
    ("IndarysManor before PaxRedoran", "LGNPC_IndarysManor.esp", "LGNPC_PaxRedoran.esp"),
    ("HRR before TelUvirith", "House Redoran Redux.esp", "LGNPC_TelUvirith.esp"),
    ("Pax before Pax fix", "LGNPC_PaxRedoran.esp", "LGNPC_PaxRedoran - Dialogue Script Fix.esp"),
    ("Pax fix before Tel Secret Lab", "LGNPC_PaxRedoran - Dialogue Script Fix.esp", "Tel Uvirith Better Secret Lab.ESP"),
    ("TelUvirith before Tel Secret Lab", "LGNPC_TelUvirith.esp", "Tel Uvirith Better Secret Lab.ESP"),
    ("PaxRedoran before UL", "LGNPC_PaxRedoran.esp", "Uvirith's Legacy_3.53.esp"),
    ("TelUvirith before UL", "LGNPC_TelUvirith.esp", "Uvirith's Legacy_3.53.esp"),
]


def main() -> int:
    plugins = load_plugins(PROFILE / "loadorder.txt")
    insert_block_before(plugins, ["LGNPC_TelUvirith.esp"], "LGNPC_PaxRedoran.esp")

    ok, bad = validate_rules(plugins, HARD_RULES)
    if bad:
        for b in bad:
            print(" ", b, file=sys.stderr)
        return 1

    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    out = PROFILE / f"loadorder.txt.{stamp}"
    write_mo2_loadorder(out, plugins)

    watch = [
        "LGNPC_IndarysManor.esp",
        "House Redoran Redux.esp",
        "LGNPC_TelUvirith.esp",
        "LGNPC_PaxRedoran.esp",
        "LGNPC_PaxRedoran - Dialogue Script Fix.esp",
        "Tel Uvirith Better Secret Lab.ESP",
        "Uvirith's Legacy_3.53.esp",
    ]
    pos = positions(plugins, watch)
    lines = [
        f"LGNPC TelUvirith / Pax swap — {stamp}",
        "",
        "Move: LGNPC_TelUvirith.esp -> immediately before LGNPC_PaxRedoran.esp",
        "",
        "Key positions:",
        *[f"  #{pos[n]} {n}" for n in watch if n in pos],
        "",
        "Validation:",
        *ok,
    ]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Wrote {out.name}")
    for n in watch:
        if n in pos:
            print(f"  #{pos[n]} {n}")
    print(f"Report: {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
