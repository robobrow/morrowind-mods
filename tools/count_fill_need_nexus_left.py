#!/usr/bin/env python3
"""Count how many fill_need_nexus rows are 'left' (mod not yet successfully fetched)."""
from pathlib import Path

WORKSPACE = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
FILL_NEED = WORKSPACE / "fill_need_nexus.txt"
RESULTS_DIR = WORKSPACE / "nexus_fetch_results"

# Mod names we've successfully fetched (from batch notes + fetch result files).
# Map fill_need_nexus "Mod Name" (col 2) -> we use normalized match.
FETCHED_MOD_NAMES = {
    "Property in Town",
    "Morrowind Crafting Houses 1.1",
    "Lady of Maar Gan",
    "White Suran 2 - MD Edition",
    "Seyda Neen Player Home 418",
    "Suran - Oran Manor Gardens",
    "Vivec Lighthouse",
    "Balmora Outskirts - Stoneflower trading post",
    "The Ebonheart Lighthouse",
    "Balmora Guilds Expanded",
    "Ruined Molag Mar",
    "Balmora Gravemarket",
    "Exquisite clothing merchant in Balmora and Higher enchantability gear",
    "Hanging Gardens of Suran",
    "More wells - an addon for Ashfall",
    "Tel Aruhn Chronicles",
    "Interesting Outfits - Solstheim",
    "The Stone Halls of Solstheim - Reforged",
    "Raven Rock Enhanced",
    "Raven Rock Smithy",
    "Raven Rock Trader",
    "Solstheim Mage Tower Lite for TOTSP",
    "Kumarahaz - The Bandit Lair",
    "Waterfalls Tweaks",
    "Azuras Coast Redone",
    "True Lights and Darkness - Necro Edit",
    "True Lights and Darkness",
    "Magical lights for Telvanni",
    "Chalk for Wares",
    "Glowbugs Automated",
    "The Midnight Oil - Lighting Overhaul",
    "The Key Mod",
    "Tales from the Ashlands - The Great Hive Baan Binif",
    "Maar Gan - Town of Pilgrimage",
    "Baram Ancestral Tomb - Marbled Zafirbel Bay Compatibility Patch",
    "The Doors of Oblivion 1.4 latest .esp only",
    "Concept Art Molag Amur Region - The Great Scathes",
    "Interesting Outfits - Project Cyrodiil Guards",
    "Interesting Outfits - SHOTN Guards",  # 56803
    "Botanical Haven - Suran Apothecary Redux",  # 53332
    "Interesting Outfits - Imperials",
    "Even Seedier Eight Plates",
    "Balmora Boat Service",
    "Tel Mawia",
    "4. Tales of Tel Branora and Kumarahaz Patch",
    "Tethered Tel Branora",
    "Meteorite Ministry",
    "Of Melodies and Moonlight - A Sadrith Mora Artist",
    "Secrets of the Crystal City",
    "Of Musk and Mer - A Sadrith Mora Tale",
    "Divine Eater Redux",
    "The Waters of His Glory",
    "Almalexia's Chamber Overhaul",
    "Immersive Morrowind",
    "OAAB Livelier Lucky Lockup",
    "Suran - Oran Manor Gardens - White Suran Patch",  # 56047 same mod
    "Atmospheric Delights Patch - White Suran",       # White Suran family
    "Atmospheric Delights 2.0",
    "What The Heart Kneads",
    "SnowPrinceArmorReduxBMA",
    "Blue Kanet Organic Integration",
    "Fireflies",
    "Varo Manor",
    "Skywind Concept Art Arena",
    "Rat in the Pot - OAAB-ified and TR'd",
    "Maar Gan Walls - The Bulwark of St. Roris",
    "Sadrith Mora - OAAB Market",
    "Of Murk and Mussels - A Sadrith Mora Trader",
    "The Guar Whisperer",
    "Drunk in Morrowind (MWSE)",
    "Bountiful Blue Kanet",
    "Molag Mar Light Addon",
    "Lustrous Pearls",
    "All Races and Classes Unlocked - Vanilla and Tamriel_Data",
    "Petting the Scribs n' Shalks",  # 52116 Pet the Damn Scrib
    "Pet the Damn Scrib",
    "Feed the Animals",
    "Frostmoth Repaired - TotSP",
    "Frostmoth Repaired TotSP",
    "Vurt's Northern Ashlands Overhaul",  # 29399
    "Believably better Caius Cosades home. More storage containers. Vanilla friendly",  # 57011
    "Cool Khuul Docks",  # 47852
    "Crabs Diversity",  # 49103 N'wah's Work
    "Peaceful fish and Cephalopod",  # 49103 N'wah's Work
    "Baram Ancestral Tomb",  # 57449
    "Last Voyage of the Deep Sea Mariner book",  # 57148
    "OAAB Classes",  # 49045 OAAB Integrations
    "Mora Uvirith Dark",  # 56576
    "Mora Uvirith Dark - Creature Spawn Remover",  # 57961
    "Uvirith's Legacy Secret Lab QoL",  # 53973
}

def normalize(s: str) -> str:
    return " ".join(s.split()).strip()

def main():
    lines = FILL_NEED.read_text(encoding="utf-8", errors="replace").strip().splitlines()
    # Skip comment
    rows = []
    for line in lines:
        if line.startswith("#") or not line.strip():
            continue
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        plug, mod = parts[0].strip(), normalize(parts[1])
        rows.append((plug, mod))

    total = len(rows)
    fetched_normalized = {normalize(m) for m in FETCHED_MOD_NAMES}

    left_entries = []
    for plug, mod in rows:
        if mod in fetched_normalized:
            continue
        left_entries.append((plug, mod))

    left_count = len(left_entries)
    print(f"fill_need_nexus.txt: {total} plugin rows (current file)")
    print(f"Fetched (mod name matched): {total - left_count}")
    print(f"Left (mod not fetched): {left_count}")
    print()
    print("Left plugins (plug -> mod name):")
    for plug, mod in left_entries:
        print(f"  {plug} -> {mod}")

if __name__ == "__main__":
    main()
