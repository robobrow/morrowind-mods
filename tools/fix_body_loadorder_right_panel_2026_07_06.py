#!/usr/bin/env python3
"""Right-panel fix: consolidate body/clothes/robes cluster; remove tail orphans."""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from early_framework_lib import idx_of, load_plugins, write_mo2_loadorder

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")

# Early body hub (before Divine Dreugh) — matches audit_body_gear + left-panel stack.
BODY_EARLY_CLUSTER = [
    "Better Bodies.esp",
    "BetterTRBodies.ESP",
    "Better Morag Tong Armor.ESP",
    "Better Clothes Complete.ESP",
    "Better Clothes Complete - Bodypart Race Fix.ESP",
    "Better Robes.ESP",
    "Better Robes TR.esp",
    "Mage Robes.ESP",
    "ESO Shimmerene Soiree.ESP",
]

ANCHOR = "Divine Dreugh Redux.ESP"

# Stragglers after Julan tail — remove / relocate into cluster above.
TAIL_STRAGGLERS = set(BODY_EARLY_CLUSTER) | {
    "Thirsk Expanded.esp",  # use Thirsk Expanded for TOTSP.ESP only
}

DISABLE = {
    "Kawaiijiit AddOn - Shorter Khajiit.ESP",
    "Kawaiijiit - Standalone.ESP",
}

HARD_RULES = [
    ("Tamriel_Data before BetterTRBodies", "Tamriel_Data.esm", "BetterTRBodies.ESP"),
    ("Better Bodies before BetterTRBodies", "Better Bodies.esp", "BetterTRBodies.ESP"),
    ("BC before bodypart fix", "Better Clothes Complete.ESP", "Better Clothes Complete - Bodypart Race Fix.ESP"),
    ("Better Robes before TR patch", "Better Robes.ESP", "Better Robes TR.esp"),
    ("Robes TR before Mage Robes", "Better Robes TR.esp", "Mage Robes.ESP"),
    ("Mage Robes before Divine Dreugh", "Mage Robes.ESP", "Divine Dreugh Redux.ESP"),
    ("Shimmerene after Mage Robes", "Mage Robes.ESP", "ESO Shimmerene Soiree.ESP"),
    ("Shimmerene before Divine Dreugh", "ESO Shimmerene Soiree.ESP", "Divine Dreugh Redux.ESP"),
    ("Better Bodies before Divine Dreugh", "Better Bodies.esp", "Divine Dreugh Redux.ESP"),
    ("Thirsk TOTSP before children patch", "Thirsk Expanded for TOTSP.ESP", "Tomb of snow prince_MW_Chilren_Patch.ESP"),
    ("LW CoM after LGNPC Seyda", "LGNPC_SeydaNeen.esp", "LW CoM Patch.ESP"),
    ("PlayableChildren after LW CoM", "LW CoM Patch.ESP", "PlayableChildrenRaceCheck.esp"),
    ("Mage Robes before RoHT patch", "Mage Robes.ESP", "Mage Robes - Rise of House Telvanni.ESP"),
    ("RoHT before RoHT Mage Robes", "ROHT_2_0_8.ESP", "Mage Robes - Rise of House Telvanni.ESP"),
    ("Julan last", "Julan and TR patch.esp", "Julan in the Crystal City.ESP"),
]


def validate(plugins: list[str]) -> list[str]:
    errors: list[str] = []
    if plugins[-1] != "Julan in the Crystal City.ESP":
        errors.append(f"last plugin must be Julan in the Crystal City.ESP, got {plugins[-1]!r}")
    if "Thirsk Expanded.esp" in plugins:
        errors.append("forbidden Thirsk Expanded.esp (use Thirsk Expanded for TOTSP.ESP)")
    for label, before, after in HARD_RULES:
        if before not in plugins or after not in plugins:
            continue
        if plugins.index(before) > plugins.index(after):
            errors.append(f"{label}: {before!r} must load before {after!r}")
    return errors


def patch(plugins: list[str]) -> tuple[list[str], list[str]]:
    changes: list[str] = []
    for name in DISABLE:
        if name in plugins:
            plugins.remove(name)
            changes.append(f"removed disabled: {name}")

    if ANCHOR not in plugins:
        raise ValueError(f"anchor missing: {ANCHOR}")

    missing = [p for p in BODY_EARLY_CLUSTER if p not in plugins]
    if missing:
        raise ValueError(f"required body plugins missing from profile: {missing}")

    removed_tail = [p for p in plugins if p in TAIL_STRAGGLERS]
    if removed_tail:
        changes.append(f"stripped scattered/tail body plugins: {removed_tail}")

    rest = [p for p in plugins if p not in TAIL_STRAGGLERS]
    idx = rest.index(ANCHOR)
    out = rest[:idx] + BODY_EARLY_CLUSTER + rest[idx:]
    changes.append(
        "body cluster -> before Divine Dreugh: "
        + " | ".join(BODY_EARLY_CLUSTER)
    )
    return out, changes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=PROFILE / "loadorder.txt")
    args = parser.parse_args()
    source = args.source if args.source.is_absolute() else PROFILE / args.source
    if not source.is_file():
        print(f"missing {source}", file=sys.stderr)
        return 1

    plugins, changes = patch(load_plugins(source))
    bad = validate(plugins)
    if bad:
        for b in bad:
            print(" ", b, file=sys.stderr)
        return 1

    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    out = PROFILE / f"loadorder.txt.{stamp}"
    write_mo2_loadorder(out, plugins)

    print(f"source: {source.name}")
    print(f"wrote: {out.name} ({len(plugins)} plugins)")
    for c in changes:
        print(f"  {c}")
    pos = {n: i + 1 for i, n in enumerate(plugins)}
    print("positions:")
    for n in BODY_EARLY_CLUSTER:
        print(f"  #{pos[n]} {n}")
    print(f"  last: #{pos['Julan in the Crystal City.ESP']} Julan in the Crystal City.ESP")
    print(f"\npython tools/apply_profile_loadorder.py --source {out.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
