#!/usr/bin/env python3
from pathlib import Path

LOADORDER = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
)

RULES: list[tuple[str, str, str]] = [
    ("Rise of House Telvanni.esm", "Uvirith's Legacy_3.53.esp", "ROHT ESM before UL"),
    ("LGNPC_TelUvirith.esp", "Uvirith's Legacy_3.53.esp", "LGNPC before UL"),
    ("Uvirith's Legacy_3.53.esp", "Uvirith's Legacy 3.53 Sorrow heart of tel fyr patch.ESP", "UL before Sorrow"),
    ("Uvirith's Legacy_3.53.esp", "UL_3.5_MWSE_Add-on.esp", "UL before MWSE addon"),
    ("Uvirith's Legacy_3.53.esp", "UL_Chess_Add-on.esp", "UL before Chess"),
    ("Uvirith's Legacy_3.53.esp", "UL_CoM_Add-on.esp", "UL before CoM"),
    ("Uvirith's Legacy_3.53.esp", "ROHT_2_0_8.ESP", "UL before ROHT ESP"),
    ("ROHT_2_0_8.ESP", "UL_3.5_RoHT_1.52_Add-on.esp", "ROHT before UL-RoHT addon"),
    ("Uvirith's Legacy_3.53.esp", "Building Up Uvirith's Legacy1.1.ESP", "UL before BUUL"),
    ("Building Up Uvirith's Legacy1.1.ESP", "TR_Factions.esp", "BUUL before TR_Factions"),
    ("TR_Factions.esp", "The Archmagister's Abode.ESP", "TR_Factions before Archmagister"),
    ("Uvirith's Legacy_3.53.esp", "UL_-_OAAB_Tel_Mora_Patch.esp", "UL before Tel Mora patch"),
    ("OAAB_Tel Mora.ESP", "UL_-_OAAB_Tel_Mora_Patch.esp", "OAAB Tel Mora before UL patch"),
    ("Building Up Uvirith's Legacy1.1.ESP", "Uvirith's Legacy_3.53 - Script Fix.esp", "BUUL before Script Fix"),
    ("Uvirith's Legacy_3.53.esp", "Uvirith's Legacy_3.53 - Script Fix.esp", "UL before Script Fix"),
    ("Solstheim Tomb of The Snow Prince.esm", "TOTSP_Patch_for_Purists_5.0.6.esp", "TOTSP esm before PfP"),
    ("TOTSP_Patch_for_Purists_5.0.6.esp", "TOTSP TD Content Integration.esp", "PfP before TD Integration"),
    ("TOTSP_Patch_for_Purists_5.0.6.esp", "GITD_WL_RR_Interiors.esp", "PfP before GITD WL"),
    ("TOTSP_Patch_for_Purists_5.0.6.esp", "TOTSP_Forceful_Travel_NPC_Override.ESP", "PfP before Forceful Travel"),
    ("TOTSP TD Content Integration.esp", "TOTSP_Forceful_Travel_NPC_Override.ESP", "TD before Forceful Travel"),
    ("BT_Whitewolf_2_0_HOTV+STOTSPv2_3_Landscape_Patch.esp", "Raven Rock Enhanced for TOTSP.ESP", "landscape before RR Enhanced"),
    ("TOTSP_Patch_for_Purists_5.0.6.esp", "Grandfather Frost - TOTSP.ESP", "PfP before Grandfather Frost"),
    ("Grandfather Frost - TOTSP.ESP", "Thirsk Expanded for TOTSP.ESP", "GF before Thirsk"),
    ("Thirsk Expanded for TOTSP.ESP", "Tomb of snow prince_MW_Chilren_Patch.ESP", "Thirsk before CoM patch"),
    ("The Doors of Oblivion 1.4.esp", "Doors of Oblivion+TOTSP Patch.esp", "DoO before TOTSP patch"),
    ("Stone Halls of Solstheim.ESP", "Stone Halls of Solstheim_TotSP.ESP", "Stone Halls before TOTSP patch"),
    ("Landmarks - for Bloodmoon.ESP", "Landmarks - for TOTSP.ESP", "Landmarks BM before TOTSP"),
]


def main() -> None:
    plugins = [
        l.strip()
        for l in LOADORDER.read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.startswith("#")
    ]
    idx = {p: i for i, p in enumerate(plugins)}
    fails: list[str] = []
    oks: list[str] = []
    for before, after, label in RULES:
        bi, ai = idx.get(before), idx.get(after)
        if bi is None or ai is None:
            missing = before if bi is None else after
            print(f"SKIP ({label}): missing {missing}")
            continue
        if bi < ai:
            oks.append(f"OK ({label}): {before} #{bi+1} < {after} #{ai+1}")
        else:
            fails.append(
                f"FAIL ({label}): {before} #{bi+1} should be BEFORE {after} #{ai+1}"
            )
    print("=== UL + TOTSP ORDER AUDIT ===\n")
    for f in fails:
        print(f)
    for o in oks:
        print(o)
    print(f"\nOK: {len(oks)}  FAIL: {len(fails)}")

    # Show key plugin positions
    keys = [
        "Solstheim Tomb of The Snow Prince.esm",
        "TOTSP_Patch_for_Purists_5.0.6.esp",
        "LGNPC_TelUvirith.esp",
        "Uvirith's Legacy_3.53.esp",
        "Building Up Uvirith's Legacy1.1.ESP",
        "TR_Factions.esp",
        "The Archmagister's Abode.ESP",
        "ROHT_2_0_8.ESP",
        "UL_3.5_RoHT_1.52_Add-on.esp",
        "Uvirith's Legacy_3.53 - Script Fix.esp",
    ]
    print("\nKey positions:")
    for k in keys:
        if k in idx:
            print(f"  #{idx[k]+1:3d} {k}")


if __name__ == "__main__":
    main()
