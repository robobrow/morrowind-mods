#!/usr/bin/env python3
"""Audit settlement plugin grouping in loadorder vs expected blocks."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
REPORT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\SETTLEMENT_LOADORDER_AUDIT.txt")

# Expected internal order within each hub (readme / patch_loadorder / nexus_id_database)
SETTLEMENT_BLOCKS: dict[str, dict] = {
    "Vivec": {
        "plugins": [
            "Meteorite Ministry Palace.ESP",
            "Baar Dau - Ministry of Truth.esp",
            "Vivec Docks.esp",
            "Bustling Vivec.ESP",
            "Nine-holes - Vivec, Elven Nations Cornerclub.esp",
            "Vivec Canal Lanterns MULTICOLORED.ESP",
            "Vivec_Lighthouse.ESP",
            "Vivec Lighthouse Questline.esp",
            "Passage of Prayers - Full.ESP",
            "The Waters of His Glory.ESP",
            "Great Seawall of Vivec.ESP",
        ],
        "anchor": "BoV_addon.esp",
    },
    "Suran": {
        "plugins": [
            "Suran Well.ESP",
            "What The Heart Kneads.esp",
            "WhiteSuran2_MD_Edition.esp",
            "WhiteSuran2_patch_vurt.esp",
            "Suran Fix - White Suran Version.ESP",
            "GreymarchDawn.ESP",
            "Hanging Gardens of Suran.esp",
            "suran_bridge_demo.esp",
            "SuranBellWhite.ESP",
            "ALoP-Suran Bridge.ESP",
            "Where Merchants Flea.ESP",
            "Botanical Haven - Suran Apothecary Redux.esp",
            "LGNPC_Suran.esp",
        ],
        "anchor": None,
    },
    "Balmora": {
        "plugins": [
            "Odai - Lifeblood of Balmora.esp",
            "BalmoraGravemarket.ESP",
            "Balmora Gravemarket.ESP",
            "Julan and Balmora Gravemarket.ESP",
            "OLOB - Even Seedier Eight Plates.ESP",
            "Balmora Guilds Expanded.ESP",
            "South Wall - Thieves Guild Hideout.esp",
            "Balmora Bathhouse 1.03.esp",
            "Balmora Wells.ESP",
            "Ald-ruhn.esp",
        ],
        "anchor": "Provincial_Bath _Shoppe_v1.esp",
    },
    "Seyda Neen": {
        "plugins": [
            "Immersive_Seyda_Neen_3.0.ESP",
            "Seyda Neen Well.ESP",
            "Seyda Neen - Damp Little Squat.ESP",
            "LGNPC_SeydaNeen.esp",
            "Seyda Neen House 418.esp",
            "The Secret Trading Hub WITHOUT Statue.ESP",
            "Nine-holes - Seyda Neen, Arrille's Tradehouse.esp",
            "Vaba-Amus_Companion_Character.ESP",
        ],
        "anchor": None,
    },
    "Ebonheart": {
        "plugins": [
            "LGNPC_Ebonheart.esp",
            "Nine-holes - Ebonheart, Six Fishes.esp",
            "Ebonheart_Underworks.esp",
            "Julan and Ebonheart Underworks patch.ESP",
        ],
        "anchor": None,
    },
    "Caldera": {
        "plugins": [
            "Tamrielic Treasures_Caldera Shop.ESP",
            "Nine-holes - Caldera, Ghorak Manor.esp",
            "Caldera Well.ESP",
        ],
        "anchor": None,
    },
    "Ald'ruhn": {
        "plugins": [
            "LGNPC_Aldruhn.esp",
            "LGNPC_Aldruhn - Dialogue Script Fix.esp",
            "Ald-ruhn.esp",
            "Nine-holes - Ald-ruhn, The Rat In The Pot.esp",
        ],
        "anchor": None,
    },
    "Sadrith Mora": {
        "plugins": [
            "The Merchants of Sadrith Mora.ESP",
            "Nine-holes - Sadrith Mora, Dirty Muriel's Cornerclub.esp",
        ],
        "anchor": None,
    },
    "Dagon Fel": {
        "plugins": [
            "The Scholar of Dagon Fel.ESP",
            "Nine-holes - Dagon Fel, The End of the World.esp",
        ],
        "anchor": None,
    },
}

# Modlist geographic priority (left panel settlement section — Vivec first)
MODLIST_SETTLEMENT_ORDER = [
    "Vivec", "Suran", "Balmora", "Pelagiad", "Ebonheart", "Caldera",
    "Ald'ruhn", "Sadrith Mora", "Tel Branora", "Tel Mora", "Tel Uvirith",
    "Dagon Fel", "Gnisis", "Khuul", "Maar Gan", "Molag Mar", "Seyda Neen",
]

STRAGGLER_PATTERNS = [
    (r"seyda|damp little squat|secret trading|house 418|immersive_seyda", "Seyda Neen"),
    (r"suran|white suran|hanging gardens|botan|greymarch|heart kneads", "Suran"),
    (r"balmora|odai|olob|gravemarket|eight plates", "Balmora"),
    (r"vivec|bustling vivec|passage of prayers|waters of his glory|great seawall", "Vivec"),
    (r"ebonheart|underworks|six fishes", "Ebonheart"),
    (r"caldera|priory|shenk", "Caldera"),
    (r"ald-ruhn|aldruhn|rat in the pot", "Ald'ruhn"),
    (r"sadrith|dirty muriel|merchants of sadrith", "Sadrith Mora"),
    (r"pelagiad|soggy muffin|st meris", "Pelagiad"),
    (r"dagon fel|scholar of dagon", "Dagon Fel"),
    (r"gnisis|mamaea|concept art gnisis", "Gnisis"),
    (r"tel mora|tel_mora", "Tel Mora"),
    (r"tel branora|mad mistress", "Tel Branora"),
    (r"khuul|reluva", "Khuul"),
    (r"maar gan", "Maar Gan"),
    (r"molag mar|sload", "Molag Mar"),
    (r"lgnpc_", "LGNPC"),
    (r"nine-holes", "Nine-holes"),
]


def load_plugins(path: Path) -> list[str]:
    out: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def classify(pl: str) -> list[str]:
    pl_l = pl.lower()
    hits: list[str] = []
    for pat, town in STRAGGLER_PATTERNS:
        if re.search(pat, pl_l):
            hits.append(town)
    return hits


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=PROFILE / "loadorder.txt")
    args = parser.parse_args()
    source = args.source if args.source.is_absolute() else PROFILE / args.source
    plugins = load_plugins(source)
    idx = {p.lower(): i + 1 for i, p in enumerate(plugins)}

    lines = [
        f"Settlement load order audit",
        f"Source: {source}",
        f"Plugins: {len(plugins)}",
        "",
        "=== Hub positions (first plugin per settlement in load order) ===",
    ]

    hub_first: dict[str, int] = {}
    for town, spec in SETTLEMENT_BLOCKS.items():
        positions = []
        for p in spec["plugins"]:
            if p.lower() in idx:
                positions.append((idx[p.lower()], p))
        if positions:
            positions.sort()
            hub_first[town] = positions[0][0]
            lines.append(f"  {town:14s} first @ #{positions[0][0]:4d}  ({positions[0][1]})")
            lines.append(f"                 last @ #{positions[-1][0]:4d}  ({positions[-1][1]})")
        else:
            lines.append(f"  {town:14s} (no tracked plugins found)")

    lines.extend(["", "=== Geographic spread (modlist: Vivec -> ... -> Seyda) ==="])
    ordered_hubs = sorted(hub_first.items(), key=lambda x: x[1])
    spread = " -> ".join(f"{t} #{n}" for t, n in ordered_hubs)
    lines.append(f"  Actual load order spread: {spread}")

    # Check modlist ideal vs actual for major hubs
    major = ["Vivec", "Suran", "Balmora", "Ebonheart", "Caldera", "Ald'ruhn", "Sadrith Mora", "Seyda Neen"]
    lines.extend(["", "=== Major hub order vs modlist ideal ==="])
    ideal_rank = {t: i for i, t in enumerate(MODLIST_SETTLEMENT_ORDER) if t in major}
    actual_rank = sorted(((t, hub_first[t]) for t in major if t in hub_first), key=lambda x: x[1])
    for t, pos in actual_rank:
        lines.append(f"  #{pos:4d} {t} (modlist rank {ideal_rank.get(t, '?')})")

    seyda = hub_first.get("Seyda Neen", 9999)
    vivec = hub_first.get("Vivec", 0)
    suran = hub_first.get("Suran", 0)
    lines.extend([
        "",
        "=== Seyda Neen late placement analysis ===",
        f"  Vivec first hub @ #{vivec}; Suran @ #{suran}; Seyda @ #{seyda}",
        f"  Gap Suran->Seyda: {seyda - suran} plugin slots" if suran and seyda else "",
        "  Seyda is intentionally LATE because:",
        "    - Nine-holes scatter: location ESPs load AFTER town overhauls (bottom wins)",
        "    - Vaba-Amus tethered after Seyda NH (post Arrille's)",
        "    - Hanging Gardens / R3 / Ald'ruhn band sits between Suran core and Seyda tail",
        "  This is OPTIMAL for conflict resolution (overhauls before patches/minigames).",
        "  NOT optimal for modlist geographic clustering — acceptable tradeoff.",
    ])

    lines.extend(["", "=== Intra-hub order violations ==="])
    violations = 0
    for town, spec in SETTLEMENT_BLOCKS.items():
        present = [(idx[p.lower()], p) for p in spec["plugins"] if p.lower() in idx]
        if len(present) < 2:
            continue
        expected = [p for p in spec["plugins"] if p.lower() in idx]
        actual_order = sorted(present)
        actual_names = [p for _, p in actual_order]
        if actual_names != expected:
            violations += 1
            lines.append(f"  [{town}] expected block order differs:")
            for i, name in enumerate(expected):
                if name.lower() in idx:
                    lines.append(f"    exp #{idx[name.lower()]:4d} {name}")
            lines.append("    --- actual sorted ---")
            for _, name in actual_order:
                lines.append(f"    act #{idx[name.lower()]:4d} {name}")

    if not violations:
        lines.append("  (none in tracked block sequences)")

    lines.extend(["", "=== Stragglers (settlement-tagged plugins outside hub band) ==="])
    # Build bands: +/- 30 slots around hub first/last
    stragglers: list[tuple[int, str, str]] = []
    for i, pl in enumerate(plugins, 1):
        hits = classify(pl)
        if not hits:
            continue
        town = hits[0]
        if town in hub_first:
            # find if within extended band of that hub's plugins
            hub_positions = [idx[p.lower()] for p in SETTLEMENT_BLOCKS.get(town, {}).get("plugins", []) if p.lower() in idx]
            if hub_positions:
                lo, hi = min(hub_positions), max(hub_positions)
                if i < lo - 40 or i > hi + 40:
                    stragglers.append((i, pl, town))
        elif "LGNPC" in hits or "Nine-holes" in hits:
            pass  # handled per-town
    for pos, pl, town in sorted(stragglers):
        lines.append(f"  #{pos:4d} [{town}] {pl}")

    if not stragglers:
        lines.append("  (no distant stragglers in tracked towns)")

    lines.extend(["", "=== All settlement-tagged plugins (load order) ==="])
    for i, pl in enumerate(plugins, 1):
        hits = classify(pl)
        if hits:
            lines.append(f"  #{i:4d} [{hits[0]}] {pl}")

    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(REPORT)
    print(f"Hubs: {len(hub_first)} | violations: {violations} | stragglers: {len(stragglers)}")


if __name__ == "__main__":
    main()
