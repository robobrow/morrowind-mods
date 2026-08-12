#!/usr/bin/env python3
"""Restore loadorder from 17:08 backup + surgical fixes only. Do NOT touch Morrowind.ini."""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
SOURCE = PROFILE / "loadorder.txt.2026_07_05_17_08_21"
TARGET = PROFILE / "loadorder.txt"

VANILLA_SHS = "Stone Halls of Solstheim.ESP"
TOTSP_SHS = "Stone Halls of Solstheim_TotSP.ESP"
VCL = "VCL Patch for Dunmer Lantern Replacer.ESP"
VCL_ANCHOR = "Vivec Canal Lanterns MULTICOLORED.ESP"

# Tail block (user-specified order) inserted after Kado Caldera + DM_Ayleid
TAIL_BLOCK = [
    "Shroomdoliers and a Fishroomman.ESP",
    "REM_AC_LLCS_TelAruhn.ESP",
    "SadrithMoraMarketshroom.ESP",
    "Corprusarium - Sorrow Heart of Tel Fyr.ESP",
    "Well addon for Ashfall.ESP",
    "House Redoran Redux.esp",
    "PHC Tel Fyr.esp",
    "Marbled Zafirbel Bay.ESP",
    "TelFyrCompatiblityPatch.esp",
    "OAAB Market.ESP",
    "RR_Holamayan_Eng.ESP",
]

POST_MO = [
    "VFWE_merged_objects_fix.ESP",
    "SecretsOfTheCrystalCity.esp",
    "Library of Vivec Overhaul - Full.esp",
    "Library of Vivec Overhaul - Full - Dialogue Fix.esp",
    "Julan and TR patch.esp",
    "Julan in the Crystal City.ESP",
    "Tel_Aruhn_Chronicles.ESP",
    "TelvanniSeaBeacons.ESP",
]


def load_plugins(path: Path) -> list[str]:
    return [
        ln.strip()
        for ln in path.read_text(encoding="utf-8", errors="replace").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]


def remove_plugin(plugins: list[str], name: str) -> list[str]:
    target = name.lower()
    return [p for p in plugins if p.lower() != target]


def insert_after(plugins: list[str], anchor: str, items: list[str]) -> list[str]:
    out: list[str] = []
    inserted = False
    anchor_l = anchor.lower()
    for p in plugins:
        out.append(p)
        if p.lower() == anchor_l:
            for item in items:
                if item.lower() not in {x.lower() for x in out}:
                    out.append(item)
            inserted = True
    if not inserted:
        raise SystemExit(f"Anchor not found: {anchor}")
    return out


def main() -> int:
    if not SOURCE.is_file():
        print(f"Missing backup: {SOURCE}")
        return 1

    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    if TARGET.is_file():
        shutil.copy2(TARGET, PROFILE / f"loadorder.txt.{stamp}_before_restore")

    plugins = load_plugins(SOURCE)

    # --- surgical load-order fixes only ---
    plugins = remove_plugin(plugins, VANILLA_SHS)
    if TOTSP_SHS.lower() not in {p.lower() for p in plugins}:
        print("WARN: TotSP SHS missing from backup")

    plugins = remove_plugin(plugins, VCL)
    plugins = insert_after(plugins, VCL_ANCHOR, [VCL])

    # Remove tail plugins we're about to rebuild (avoid duplicates)
    for name in [
        *TAIL_BLOCK,
        *POST_MO,
        "Merged Objects.esp",
        "Kado Caldera Helvi Chest Fix.ESP",
        "DM_AyleidRemnants.ESP",
    ]:
        plugins = remove_plugin(plugins, name)

    # Re-append tail: VFWE fixes → Kado patches → tel fyr block → MO → julan → zafirbel esps
    anchor = "VFWE_key_vivec_jeweller_Definition_Fix.ESP"
    try:
        idx = next(i for i, p in enumerate(plugins) if p.lower() == anchor.lower())
    except StopIteration:
        raise SystemExit(f"Tail anchor missing: {anchor}")

    head = plugins[: idx + 1]
    tail = [
        "Kado Caldera Helvi Chest Fix.ESP",
        "DM_AyleidRemnants.ESP",
        *TAIL_BLOCK,
        "Merged Objects.esp",
        *POST_MO,
    ]
    plugins = head + tail

    TARGET.write_text("\n".join(plugins) + "\n", encoding="utf-8")
    print(f"Wrote {TARGET} ({len(plugins)} plugins)")
    print(f"  SHS vanilla removed; {TOTSP_SHS} kept")
    print(f"  {VCL} after {VCL_ANCHOR}")
    print(f"  Tail block: {len(TAIL_BLOCK)} plugins before Merged Objects")
    print(f"  Last 5: {plugins[-5:]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
