#!/usr/bin/env python3
"""Travel/waterfall tightening + sound/voice band + birthsign cluster.

1. Landscape Waterfalls / LWMW / Tweaks immediately after Moving Minecarts.
2. Voice band after CRF Voice Lines (QVG + TD patch + greetings + Sky_Main).
3. Birthsign stack after All Races and Classes Unlocked (before gnisis insert).
4. Expanded Sounds pair adjacent at merge tail.

Apply: python tools/patch_travel_voice_cluster.py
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
    idx_of,
    insert_block_after,
    insert_block_before,
    load_plugins,
    positions,
    validate_rules,
    write_mo2_loadorder,
)

REPORT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\TRAVEL_VOICE_CLUSTER_2026_07_03.txt")

WATERFALL_BLOCK = [
    "Landscape Waterfalls MW (OTR).ESP",
    "LWMW Seamless Patch.esp",
    "Waterfalls Tweaks.esp",
]

VOICE_BLOCK = [
    "Quest Voice Greetings.ESP",
    "QuestVoiceGreetings_TamrielData_patch.esp",
    "Ashlander Greetings.ESP",
    "UniqueNPC_Greet5.esp",
    "Sky_Main_greeting.esp",
]

BIRTHSIGN_BLOCK = [
    "Written in the Stars.esp",
    "On the Cusp.ESP",
    "astrologer and nightsky.esp",
]

HARD_RULES = [
    r for r in BASE_HARD_RULES
    if r[0]
    not in {
        "Ashfall before Caldera Well",  # unchanged by this pass
    }
] + [
    ("Minecarts before waterfalls", "Moving Minecarts.esp", "Landscape Waterfalls MW (OTR).ESP"),
    ("LWMW after Landscape Waterfalls", "Landscape Waterfalls MW (OTR).ESP", "LWMW Seamless Patch.esp"),
    ("Waterfalls Tweaks after LWMW", "LWMW Seamless Patch.esp", "Waterfalls Tweaks.esp"),
    ("Waterfalls before companions", "Waterfalls Tweaks.esp", "BM_CatCompanions1_0.esp"),
    ("CRF voice before QVG band", "Cutting Room Floor - Voice Lines.esp", "Quest Voice Greetings.ESP"),
    ("QVG before TD patch", "Quest Voice Greetings.ESP", "QuestVoiceGreetings_TamrielData_patch.esp"),
    ("QVG before UniqueNPC greet", "Quest Voice Greetings.ESP", "UniqueNPC_Greet5.esp"),
    ("Ashlander greet before UniqueNPC", "Ashlander Greetings.ESP", "UniqueNPC_Greet5.esp"),
    ("All Races before Written", "All Races and Classes Unlocked - Vanilla and Tamriel_Data.ESP", "Written in the Stars.esp"),
    ("Written before Cusp", "Written in the Stars.esp", "On the Cusp.ESP"),
    ("Cusp before astrologer", "On the Cusp.ESP", "astrologer and nightsky.esp"),
    ("Birthsign before R3 races", "astrologer and nightsky.esp", "R3 - Races only.esp"),
    ("Astrologians Guild before Julan patch", "Astrologians Guild.esp", "Julan and Astrologians Guild.ESP"),
    ("Vanilla Sound Levels before Expanded Sounds", "Expanded Sounds - Vanilla Sound Levels.esp", "Expanded Sounds.esp"),
    ("RealSignposts before Roadmarkers", "RealSignposts.esp", "Roadmarkers.esp"),
    ("Close Inspection before RealSignposts", "Close Inspection.esp", "RealSignposts.esp"),
]


def patch(plugins: list[str]) -> list[str]:
    changes: list[str] = []

    for block, label in [
        (WATERFALL_BLOCK, "waterfall"),
        (VOICE_BLOCK, "voice"),
        (BIRTHSIGN_BLOCK, "birthsign"),
    ]:
        found = sum(1 for n in block if idx_of(plugins, n) is not None)
        if found != len(block):
            missing = [n for n in block if idx_of(plugins, n) is None]
            raise ValueError(f"{label} block incomplete; missing: {missing}")

    insert_block_after(plugins, WATERFALL_BLOCK, "Moving Minecarts.esp")
    changes.append(f"Waterfall block (3) -> immediately after Moving Minecarts")

    insert_block_after(plugins, VOICE_BLOCK, "Cutting Room Floor - Voice Lines.esp")
    changes.append(f"Voice band (5) -> after CRF Voice Lines")

    insert_block_after(plugins, BIRTHSIGN_BLOCK, "All Races and Classes Unlocked - Vanilla and Tamriel_Data.ESP")
    changes.append(f"Birthsign stack (3) -> after All Races and Classes Unlocked")

    # Pair Expanded Sounds at merge tail
    if idx_of(plugins, "Expanded Sounds.esp") is not None:
        insert_block_after(
            plugins,
            ["Expanded Sounds.esp"],
            "Expanded Sounds - Vanilla Sound Levels.esp",
        )
        changes.append("Expanded Sounds.esp -> immediately after Vanilla Sound Levels")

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
        "Moving Minecarts.esp",
        "Landscape Waterfalls MW (OTR).ESP",
        "Waterfalls Tweaks.esp",
        "BM_CatCompanions1_0.esp",
        "Cutting Room Floor - Voice Lines.esp",
        "Quest Voice Greetings.ESP",
        "QuestVoiceGreetings_TamrielData_patch.esp",
        "UniqueNPC_Greet5.esp",
        "All Races and Classes Unlocked - Vanilla and Tamriel_Data.ESP",
        "Written in the Stars.esp",
        "astrologer and nightsky.esp",
        "Concept art Gnisis - Lightweight.ESP",
        "R3 - Races only.esp",
        "Astrologians Guild.esp",
        "Expanded Sounds - Vanilla Sound Levels.esp",
        "Expanded Sounds.esp",
    ]
    pos = positions(plugins, watch)
    lines = [
        f"Travel / voice / birthsign cluster — {stamp}",
        f"Source: {source.name}",
        "",
        "Moves:",
        *[f"  - {c}" for c in changes],
        "",
        "Left in place: SNDLS idle patches (cell-specific); Astrologians Guild quest + Julan patch;",
        "  SHUT THE FUCK UP CALVUS (NPC-specific suppress).",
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
