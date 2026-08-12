#!/usr/bin/env python3
"""Audit body/clothing/armor/animation plugin placement vs modlist + mlox rules."""
from __future__ import annotations

import re
import struct
from pathlib import Path

ROOT = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
PROFILE_LO = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
)
DATA = ROOT / "Data Files"
MO2 = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\mods")

# Canonical clusters from modlist_working.txt + load_order_tweaked_compact.txt
EARLY_BCC = ["Better Clothes Complete.ESP", "Better Clothes Complete - Bodypart Race Fix.ESP"]
BODY_CORE = [
    "Better Bodies.esp",
    "BetterTRBodies.ESP",
    "Better Morag Tong Armor.ESP",
    "Better Robes.ESP",
    "Better Robes TR.esp",
    "Mage Robes.ESP",
    "Divine Dreugh Redux.ESP",
    "Divine Eater Redux.ESP",
    "Glowing_Mines.ESP",
    "ImperialDragonScale.ESP",
    "Arach_BlankUniques.ESP",
    "kns.ESP",
    "Masked Helmets Blight Resist.esp",
    "Jean Shorts.ESP",
    "PTR Weapons & Armor on VV.ESP",
    "DM_CrownOfUrshilaku.ESP",
    "ESO Shimmerene Soiree.ESP",
]
BODY_TAIL = [
    "Diverse Khajiit.ESP",
    "MacKom_Hairs.ESP",
    "Royal_Barenziah.ESP",
    "Complete Armor Joints.esp",
]
GEAR_OUTFITS = [
    "sm_dress.ESP",
    "Vash_Trenchcoat_Clean.esp",
    "VA_clothes.ESP",
]
YAGD = [
    "Yet Another Guard Diversity - Ordinator.ESP",
    "Yet Another Guard Diversity - Hlaalu.ESP",
    "Yet Another Guard Diversity - Imperial.ESP",
    "Yet Another Guard Diversity - Telvanni (Full Cephalopod).ESP",
    "Yet Another Guard Diversity - Redoran.ESP",
]
VFWE_GEAR = [
    "VFWE_Wizard_Robes_Addon.ESP",
    "OAAB_cephalopod armor patch.ESP",
    "Redoran Exile Armor.ESP",
    "VFWE_Bloodmoon_NPCs (Bloodmoon Rebalance).ESP",
    "VFWE_Daedric Shrines Addon.ESP",
    "VFWE - The Fires of Orc Patch.ESP",
]
WEAPONS_TAIL = [
    "Indoril Glass Armor.ESP",
    "Kawaiijiit AddOn - Shorter Khajiit.ESP",
    "Ebony Claymore.esp",
    "Kawaiijiit - Standalone.ESP",
    "Kawaiijiit.ESP",
    "Steel_broadsword_alternative.esp",
    "Psy_IronMeshImprove_Uniques_I.esp",
    "Psy_IronMeshImprove_Uniques_BMI.esp",
    "Psy_IronMeshImprove_Uniques_BME.esp",
    "Psy_IronMeshImprove_Uniques_E.esp",
]
FTG = ["FTG.esp", "FTG_Pants_VanillaBodyFix.esp"]
UNIFORM = [
    "Where's Your Uniform.ESP",
    "Where's Your Uniform - Endgame Medium Armor Patch.ESP",
]
ROHT_ROBES = ["Mage Robes - Rise of House Telvanni.ESP"]
TOTSP_ARMOR = ["Missing snow armor.esp", "Snow Prince Armor Redux.ESP"]

HARD_RULES = [
    ("BCC before bodypart fix", "Better Clothes Complete.ESP", "Better Clothes Complete - Bodypart Race Fix.ESP"),
    ("Tamriel_Data before BetterTRBodies", "Tamriel_Data.esm", "BetterTRBodies.ESP"),
    ("Better Bodies before BetterTRBodies", "Better Bodies.esp", "BetterTRBodies.ESP"),
    ("Better Bodies before Divine Dreugh", "Better Bodies.esp", "Divine Dreugh Redux.ESP"),
    ("Better Bodies before Divine Eater", "Better Bodies.esp", "Divine Eater Redux.ESP"),
    ("Better Robes before Better Robes TR", "Better Robes.ESP", "Better Robes TR.esp"),
    ("Mage Robes before RoHT patch", "Mage Robes.ESP", "Mage Robes - Rise of House Telvanni.ESP"),
    ("RoHT before RoHT Mage Robes patch", "ROHT_2_0_8.ESP", "Mage Robes - Rise of House Telvanni.ESP"),
    ("Better Morag Tong before R3 Morag Tong opt", "Better Morag Tong Armor.ESP", "R3 - Optional - Morag Tong Polished.esp"),
    ("PTR before uniform", "PTR Weapons & Armor on VV.ESP", "Where's Your Uniform.ESP"),
    ("Uniform before endgame patch", "Where's Your Uniform.ESP", "Where's Your Uniform - Endgame Medium Armor Patch.ESP"),
    ("FTG before pants fix", "FTG.esp", "FTG_Pants_VanillaBodyFix.esp"),
    ("Kawaiijiit standalone before full", "Kawaiijiit - Standalone.ESP", "Kawaiijiit.ESP"),
    ("VFWE esm before VFWE patches", "Vanilla friendly wearables expansion.esm", "OAAB_cephalopod armor patch.ESP"),
    ("Bloodmoon Rebalance before VFWE BM NPCs", "Bloodmoon Rebalance.ESP", "VFWE_Bloodmoon_NPCs (Bloodmoon Rebalance).ESP"),
]


def read_esp_masters(path: Path) -> dict:
    if not path.exists():
        return {"exists": False}
    data = path.read_bytes()
    if len(data) < 16 or data[:4] != b"TES3":
        return {"exists": True, "error": "not TES3"}
    off = 16
    masters: list[str] = []
    records = 0
    while off + 8 <= len(data):
        rec, size = data[off : off + 4], struct.unpack("<I", data[off + 4 : off + 8])[0]
        off += 8
        body = data[off : off + size]
        off += size
        if rec == b"HEDR" and len(body) >= 8:
            records = struct.unpack("<fI", body[:8])[1]
        elif rec == b"MAST":
            masters.append(body.split(b"\x00")[0].decode("latin-1", "replace"))
    return {"exists": True, "masters": masters, "records": records}


def find_plugin(name: str) -> Path | None:
    mo2_mods = Path(r"C:\Games\Morrowind mods\Mods")
    for base in (DATA, MO2, mo2_mods):
        hits = list(base.glob(f"**/{name}"))
        if hits:
            return hits[0]
    return None


def pos(order: list[str], name: str) -> int | None:
    try:
        return order.index(name) + 1
    except ValueError:
        return None


def main() -> None:
    order = [
        ln.strip()
        for ln in PROFILE_LO.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]
    idx = {n: i + 1 for i, n in enumerate(order)}

    print("=== BODY / GEAR / ANIMATION LOAD ORDER AUDIT ===\n")
    print(f"Total plugins: {len(order)}\n")

    # Hard rules
    fails = 0
    print("--- HARD ORDER RULES ---")
    for label, a, b in HARD_RULES:
        pa, pb = idx.get(a), idx.get(b)
        if pa is None or pb is None:
            missing = a if pa is None else b
            print(f"SKIP [{label}] missing: {missing}")
            continue
        ok = pa < pb
        mark = "OK" if ok else "FAIL"
        if not ok:
            fails += 1
        print(f"{mark} [{label}] {a} (#{pa}) -> {b} (#{pb})")

    # Cluster contiguity / modlist grouping
    print("\n--- MODLIST CLUSTERS (position) ---")
    clusters = [
        ("Early BCC", EARLY_BCC),
        ("Body core (homes block anchor)", BODY_CORE),
        ("Body tail (Section 12 late)", BODY_TAIL),
        ("Outfit ESPs (YAGD block)", GEAR_OUTFITS),
        ("YAGD modules", YAGD),
        ("FTG (Seyda Neen section)", FTG),
        ("TOTSP armor", TOTSP_ARMOR),
        ("Weapon mesh tail", WEAPONS_TAIL),
    ]
    for name, plugins in clusters:
        positions = [idx[p] for p in plugins if p in idx]
        missing = [p for p in plugins if p not in idx]
        if not positions:
            print(f"{name}: NOT IN LOAD ORDER")
            continue
        span = max(positions) - min(positions) + 1
        contig = span == len(positions)
        print(
            f"{name}: #{min(positions)}-#{max(positions)} "
            f"({len(positions)} plugins, span={span}, contiguous={'yes' if contig else 'NO'})"
        )
        if missing:
            print(f"  missing: {', '.join(missing)}")

    # Scattered body mods — modlist wants together in Section 12
    print("\n--- SCATTER ANALYSIS (modlist Section 12 intent) ---")
    section12_plugins = EARLY_BCC + BODY_CORE + BODY_TAIL + ["Royal_Barenziah.ESP"]
    present = [p for p in section12_plugins if p in idx]
    if present:
        lo, hi = min(idx[p] for p in present), max(idx[p] for p in present)
        print(
            f"Section-12 body/clothes span: #{lo}-#{hi} ({hi - lo + 1} slots for {len(present)} plugins)"
        )
        outliers = []
        for p in BODY_TAIL + ["MacKom_Hairs.ESP", "Diverse Khajiit.ESP", "Complete Armor Joints.esp"]:
            if p in idx and (idx[p] < 172 or idx[p] > 200):
                if p in BODY_TAIL or p in ("MacKom_Hairs.ESP", "Diverse Khajiit.ESP", "Complete Armor Joints.esp"):
                    outliers.append((p, idx[p]))
        for p, n in sorted(outliers, key=lambda x: x[1]):
            print(f"  OUTLIER: {p} at #{n} (body cluster anchor is #172-185)")

    # BCC split from robes/bodies
    if "Better Clothes Complete.ESP" in idx and "Better Bodies.esp" in idx:
        gap = idx["Better Bodies.esp"] - idx["Better Clothes Complete.ESP"]
        print(f"\nBCC (#{idx['Better Clothes Complete.ESP']}) to Better Bodies (#{idx['Better Bodies.esp']}): {gap - 1} plugins between")

    # ESP inspection
    print("\n--- ESP MASTER / RECORD CHECK ---")
    inspect = (
        BODY_CORE
        + BODY_TAIL
        + FTG
        + UNIFORM
        + ["R3 - Optional - Morag Tong Polished.esp", "Morag Tong Redux.esp", "Vurt_Better_Clothes_Textures.esp"]
    )
    for name in inspect:
        path = find_plugin(name)
        if not path:
            print(f"MISSING FILE: {name}")
            continue
        info = read_esp_masters(path)
        if info.get("error"):
            print(f"{name}: {info['error']}")
        else:
            masters = ", ".join(info.get("masters", [])) or "(none)"
            print(f"{name}: {info.get('records', '?')} records | masters: {masters}")

    # Conflicts / disabled checks
    print("\n--- CONFLICT / CHOICE CHECKS ---")
    checks = [
        ("LeFemmArmor.esp", "removed (conflicts adamantium)"),
        ("adamantiumarmor.esp", "removed"),
        ("Morag Tong Polished.esp", "replaced by Better Morag Tong Armor.ESP"),
        ("chuzei_helm_no_neck.esp", "disabled with Better Bodies"),
        ("Vurt_Better_Clothes_Textures.esp", "optional Vurt BC retexture"),
    ]
    for plug, note in checks:
        st = "ENABLED" if plug in idx else "absent"
        print(f"  {plug}: {st} — {note}")

    print(f"\nSUMMARY: {fails} hard rule FAIL(s)")
    if fails:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
