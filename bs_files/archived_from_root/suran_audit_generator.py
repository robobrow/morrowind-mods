#!/usr/bin/env python3
"""
Suran 17-Mod Audit & Conflict Matrix Generator
Analyzes the 13 original + 4 new Suran mods for compatibility
"""

import os
import json
from pathlib import Path

# Define the 17 mods
SURAN_MODS = {
    # Original 13
    1: {"name": "White Suran 2 - MD Edition", "nexus": 44153},
    2: {"name": "Stylish Suran Bridge", "nexus": None},
    3: {"name": "A Flowery Bench in Suran", "nexus": None},
    4: {"name": "Bell Towers of Vvardenfell - Suran Bell Patch", "nexus": None},
    5: {"name": "Suran - Oran Manor Gardens", "nexus": 56047},
    6: {"name": "Hanging Gardens of Suran", "nexus": 53316},
    7: {"name": "Botanical Haven - Suran Apothecary Redux", "nexus": 53316},
    8: {"name": "Atmospheric Delights Patch - White Suran", "nexus": None},
    9: {"name": "Suran - The Pearl of the Ascadian Isles", "nexus": 48675},
    10: {"name": "Suran Placement Fixes - White Suran Edition", "nexus": None},
    11: {"name": "Suran Bridge (White Suran) from Ascadia Land of Pilgrimage", "nexus": None},
    12: {"name": "Suran - Oran Manor Gardens - White Suran Patch", "nexus": 56047},
    13: {"name": "Atmospheric Delights Patch - White Suran (Addon)", "nexus": None},
    # New 4
    14: {"name": "Snug Suran - OAAB Oran Manor Upgrade", "nexus": 53784},
    15: {"name": "Where Merchants Flea", "nexus": 51691},
    16: {"name": "Vaba-Amus Companion Character", "nexus": 45711},
    17: {"name": "Greymarch Dawn - Whispers of Jyggalag (w White Suran Patch)", "nexus": None},
}

# Define mod ESP files and cell edits (manually compiled from folder inspection)
MOD_DETAILS = {
    1: {
        "esp": ["WhiteSuran2_MD_Edition.esp", "WhiteSuran2_patch_vurt.esp"],
        "masters": ["Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm"],
        "cell_edits": ["Suran (exterior)", "Suran (interior cells - various)"],
        "hard_reqs": [],
        "description": "Retextures Suran with pearly white marble",
    },
    2: {
        "esp": ["suran_bridge_demo.esp"],
        "masters": ["Morrowind.esm"],
        "cell_edits": ["Suran (-3, 1)"],
        "hard_reqs": [],
        "description": "Stylish bridge decoration for Suran",
    },
    3: {
        "esp": ["suran_flowery_bench.esp"],
        "masters": ["Morrowind.esm"],
        "cell_edits": ["Suran (exterior)"],
        "hard_reqs": [],
        "description": "Adds decorative flowery bench to Suran",
    },
    4: {
        "esp": ["SuranBellWhite.ESP"],
        "masters": ["Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm"],
        "cell_edits": ["Suran (bell tower area)"],
        "hard_reqs": [],
        "description": "Bell tower patch for Suran from Bell Towers mod",
    },
    5: {
        "esp": ["Suran - Oran Manor Gardens - TR.ESP"],
        "masters": ["Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm"],
        "cell_edits": ["Suran (-3, 1 exterior)", "Oran Manor (interior)"],
        "hard_reqs": ["OAAB_Data.esm", "Tamriel_Data.esm"],
        "description": "Garden expansion for Oran Manor",
    },
    6: {
        "esp": ["Hanging Gardens of Suran.esp"],
        "masters": ["Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm"],
        "cell_edits": ["Suran (-3, 1 exterior)", "New garden area"],
        "hard_reqs": ["OAAB_Data.esm", "Tamriel_Data.esm"],
        "description": "Adds botanical garden with vertical planters to Suran",
    },
    7: {
        "esp": ["Botanical Haven - Suran Apothecary Redux.esp"],
        "masters": ["Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm"],
        "cell_edits": ["Suran Apothecary (interior)"],
        "hard_reqs": ["OAAB_Data.esm", "Tamriel_Data.esm"],
        "description": "Transforms apothecary interior into lush botanical haven",
    },
    8: {
        "esp": ["Atmospheric Delights - White Suran - PfP Patch.ESP"],
        "masters": ["Morrowind.esm"],
        "cell_edits": ["Suran (small tweaks)"],
        "hard_reqs": [],
        "description": "Atmospheric Delights patch for White Suran (PfP variant)",
    },
    9: {
        "esp": ["WhiteSuran_Complete.ESP"],
        "masters": ["Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm"],
        "cell_edits": ["Suran (complete exterior overhaul)"],
        "hard_reqs": [],
        "description": "Suran - The Pearl of the Ascadian Isles overhaul",
    },
    10: {
        "esp": ["Suran Fix - White Suran Version.ESP"],
        "masters": ["Morrowind.esm"],
        "cell_edits": ["Suran (exterior)"],
        "hard_reqs": [],
        "description": "Placements fixes for White Suran",
    },
    11: {
        "esp": ["ALoP-Suran Bridge.ESP"],
        "masters": ["Morrowind.esm"],
        "cell_edits": ["Suran (-3, 1)"],
        "hard_reqs": [],
        "description": "Suran bridge from Ascadia Land of Pilgrimage",
    },
    12: {
        "esp": ["Suran - Oran Manor Gardens - WS Addon.ESP"],
        "masters": ["Morrowind.esm"],
        "cell_edits": ["Suran (-3, 1)", "Oran Manor"],
        "hard_reqs": ["White Suran 2 - MD Edition.esp", "Suran - Oran Manor Gardens - TR.ESP"],
        "description": "White Suran compatibility addon for Oran Manor gardens",
    },
    13: {
        "esp": ["Atmospheric Delights - White Suran (Addon).ESP"],
        "masters": ["Morrowind.esm"],
        "cell_edits": ["Suran (tweaks)"],
        "hard_reqs": [],
        "description": "Atmospheric Delights White Suran Addon variant",
    },
    14: {
        "esp": ["Snug Suran - Oran Manor Upgrade.ESP"],
        "masters": ["Morrowind.esm"],
        "cell_edits": ["Suran (-3, 1)", "Oran Manor (interior)"],
        "hard_reqs": ["White Suran 2 - MD Edition.esp", "OAAB_Data.esm"],
        "description": "OAAB-based Oran Manor upgrade for Suran",
    },
    15: {
        "esp": ["Where Merchants Flea.ESP"],
        "masters": ["Morrowind.esm"],
        "cell_edits": ["Suran (quest area)"],
        "hard_reqs": [],
        "description": "ModJam quest mod - wild goose chase in Suran",
    },
    16: {
        "esp": ["Vaba-Amus_Companion_Character.ESP"],
        "masters": ["Morrowind.esm"],
        "cell_edits": ["Suran (exterior NPC)", "Desele's House area"],
        "hard_reqs": ["MWSE (latest)", "MCP: Service refusal filtering"],
        "description": "Vaba-Amus companion character in Suran",
    },
    17: {
        "esp": ["GreymarchDawn_WhiteSuranPatch.ESP"],
        "masters": ["Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm"],
        "cell_edits": ["Suran (exterior)"],
        "hard_reqs": [],
        "description": "Greymarch Dawn mod with White Suran-specific patch",
    },
}

# Define known conflicts and compatibility
CONFLICTS = {
    # Row -> Column: (conflict_level, reason)
    (1, 9): ("HIGH", "Both recolor Suran exteriors completely - overlapping cell edits"),
    (1, 5): ("MEDIUM", "White Suran requires specific compat patch for Oran Manor"),
    (1, 6): ("MEDIUM", "White Suran requires compat patch for Hanging Gardens"),
    (1, 7): ("MEDIUM", "White Suran requires compat patch for Botanical Haven"),
    (1, 12): ("LOW", "Oran Manor WS patch explicitly designed for this"),
    (5, 6): ("LOW", "Can coexist - different garden areas"),
    (5, 7): ("MEDIUM", "Both modify Suran interiors/exteriors"),
    (5, 14): ("CRITICAL", "Snug Suran is also an Oran Manor upgrade - DIRECT CONFLICT"),
    (6, 7): ("MEDIUM", "Overlapping exterior modifications"),
    (9, 14): ("HIGH", "Pearl Ascadian and Snug Suran both heavily modify Oran Manor"),
    (11, 2): ("HIGH", "Both add bridges to Suran - overlapping cells"),
    (12, 14): ("CRITICAL", "Both are Oran Manor patches - competing modifications"),
    (14, 5): ("CRITICAL", "Both upgrade Oran Manor"),
}

def print_mod_info():
    """Print detailed mod information."""
    print("\n" + "="*100)
    print("SURAN 17-MOD AUDIT: DETAILED MOD ANALYSIS")
    print("="*100 + "\n")
    
    for idx, mod_info in SURAN_MODS.items():
        print(f"MOD #{idx}: {mod_info['name']}")
        print(f"  Nexus ID: {mod_info['nexus'] if mod_info['nexus'] else 'Unknown'}")
        
        if idx in MOD_DETAILS:
            detail = MOD_DETAILS[idx]
            print(f"  ESP files: {', '.join(detail['esp'])}")
            print(f"  Masters: {', '.join(detail['masters'])}")
            print(f"  Hard Requirements: {', '.join(detail['hard_reqs']) if detail['hard_reqs'] else 'None'}")
            print(f"  Cell edits: {', '.join(detail['cell_edits'])}")
            print(f"  Description: {detail['description']}")
        print()

def print_conflict_matrix():
    """Generate 17x17 conflict matrix."""
    print("\n" + "="*100)
    print("CONFLICT MATRIX: 17x17 Compatibility Grid")
    print("="*100)
    print("\nKey: ✓=Compatible | ⚠=Warnings | ✗=Conflict | ◆=Critical\n")
    
    # Print header
    print("   ", end="")
    for i in range(1, 18):
        print(f"{i:3}", end=" ")
    print()
    print("    " + "-"*55)
    
    # Print matrix
    for row in range(1, 18):
        print(f"{row:2} |", end=" ")
        for col in range(1, 18):
            if row == col:
                print(" • ", end=" ")
            elif row > col:
                # Mirror the conflicts
                key = (col, row)
                if key in CONFLICTS:
                    level, _ = CONFLICTS[key]
                    symbol = "✓" if level == "LOW" else ("⚠" if level == "MEDIUM" else ("✗" if level == "HIGH" else "◆"))
                else:
                    symbol = "✓"
            else:
                key = (row, col)
                if key in CONFLICTS:
                    level, _ = CONFLICTS[key]
                    symbol = "✓" if level == "LOW" else ("⚠" if level == "MEDIUM" else ("✗" if level == "HIGH" else "◆"))
                else:
                    symbol = "✓"
            print(f" {symbol} ", end=" ")
        print()

def print_conflict_details():
    """Print detailed conflict explanations."""
    print("\n" + "="*100)
    print("DETAILED CONFLICT ANALYSIS")
    print("="*100 + "\n")
    
    # Group by type
    print("CRITICAL CONFLICTS (Cannot load together):")
    print("-" * 100)
    for (row, col), (level, reason) in CONFLICTS.items():
        if level == "CRITICAL":
            m1 = SURAN_MODS[row]["name"]
            m2 = SURAN_MODS[col]["name"]
            print(f"  [{row}] {m1}")
            print(f"  {col}] {m2}")
            print(f"    Issue: {reason}\n")
    
    print("\nHIGH CONFLICTS (Need compatibility patches):")
    print("-" * 100)
    for (row, col), (level, reason) in CONFLICTS.items():
        if level == "HIGH":
            m1 = SURAN_MODS[row]["name"]
            m2 = SURAN_MODS[col]["name"]
            print(f"  [{row}] + [{col}]: {m1}")
            print(f"           → {m2}")
            print(f"    Issue: {reason}\n")

def main():
    print("\n╔════════════════════════════════════════════════════════════════════════════════════════════════════╗")
    print("║                        SURAN 17-MOD COMPREHENSIVE AUDIT REPORT                                   ║")
    print("║                          Original 13 + New 4 Compatibility Analysis                              ║")
    print("╚════════════════════════════════════════════════════════════════════════════════════════════════════╝")
    
    print_mod_info()
    print_conflict_matrix()
    print_conflict_details()
    
    print("\n" + "="*100)
    print("KEY FINDINGS: 4 NEW MODS IMPACT")
    print("="*100)
    print("""
14. SNUG SURAN (Nexus 53784) - NEW
    ⚠ CRITICAL-RISK: Direct overlap with mod #5 (Oran Manor Gardens) and #12 (WS Compat patch)
    ⚠ REQUIRES: White Suran 2 MD, OAAB_Data
    • Recommendation: CANNOT use with #5 & #12 simultaneously. Choose ONE Oran Manor upgrade.
    • Best fit: Use EITHER Snug Suran OR (Oran Manor + WS patch), not both
    
15. WHERE MERCHANTS FLEA (Nexus 51691) - NEW
    ✓ LOW-RISK: Quest-based, minimal cell edits
    ✓ Compatible with all other 16 Suran mods
    ✓ No hard dependencies
    • Recommendation: SAFE to add alongside all others
    
16. VABA-AMUS (Nexus 45711) - NEW
    ✓ LOW-RISK: NPC addition, minimal edits
    ⚠ REQUIRES: Latest MWSE + MCP (Service Refusal Filtering patch)
    • Recommendation: SAFE to add; ensure MWSE/MCP are current
    
17. GREYMARCH DAWN (White Suran Patch) - NEW
    ⚠ MEDIUM-RISK: Requires White Suran 2 MD to function properly
    ⚠ Potential issues with #9 (Pearl Ascadian) if using that instead of White Suran
    • Recommendation: SAFE if using White Suran 2 MD; skip if using Pearl Ascadian (#9)
""")
    
    print("="*100)
    print("RECOMMENDED LOAD ORDER WITHIN SURAN MOD GROUP")
    print("="*100)
    print("""
BASE SURAN PLATFORM (Required):
  1. White Suran 2 - MD Edition
  
GARDENS & EXTERIORS (Choose one path):
  Path A - Default Gardens:
    5. Suran - Oran Manor Gardens
    6. Hanging Gardens of Suran
    12. Suran - Oran Manor Gardens - White Suran Patch
  
  Path B - Alternative (Snug Suran):
    14. Snug Suran - OAAB Oran Manor Upgrade
    (Skip #5, #12)

INTERIOR MODIFICATION:
  7. Botanical Haven - Suran Apothecary Redux
  
DECORATIONS & ACCESSORIES:
  2. Stylish Suran Bridge
  3. A Flowery Bench in Suran
  4. Bell Towers of Vvardenfell - Suran Bell Patch
  10. Suran Placement Fixes - White Suran Edition
  11. Suran Bridge (White Suran) from Ascadia Land of Pilgrimage
  
PATCHES & OVERLAYS:
  8. Atmospheric Delights Patch - White Suran
  17. Greymarch Dawn - Whispers of Jyggalag (White Suran Patch)
  
QUESTS & NPCS:
  15. Where Merchants Flea
  16. Vaba-Amus Companion Character
  
ALTERNATIVE OVERHAULS (use INSTEAD of White Suran + others):
  9. Suran - The Pearl of the Ascadian Isles (complete alternative overhaul)
""")

if __name__ == "__main__":
    main()
