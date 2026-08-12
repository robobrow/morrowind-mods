#!/usr/bin/env python3
"""
Reorganize modlist_working.txt into 11 logical sections.

Sections:
1. Core Engine Patches + Frameworks (TOP)
2. Wares & Economy
3. Magic Ecosystem
4. Ashfall Ecosystem
5. Quest/Dialogue Overhauls (MEC)
6. Character/Gameplay Systems
7. Worldspace Expansions
8. Player Homes
9. Sixth House & Tong
10. Visual Mods (Textures, shaders, glow, lighting, clothing)
11. Master Data Packs (VERY BOTTOM)
"""

# Keywords for each section
SECTION_KEYWORDS = {
    1: {  # Core Engine Patches + Frameworks
        'exact': [
            'Patch for Purists',
            'Skills Module',
            'The Crafting Framework',
            'Magicka Expanded',
            'Morrowind Optimization Patch',
            'Expansion Delay',
            'Skip Tutorial',
            'Expeditious Exit',
            'TES Construction Set',
            'Unofficial Morrowind Official Plugins Patched',
            'Reputation Fixes',
            'Skill Increase GMST Fix',
            'Quest Skill Reward Fix',
            'Adamantium Ore Fix',
            'Master Index Journalfix',
            'Dubdilla Location Fix',
        ],
        'contains': ['UMOPP', 'MCP']
    },
    2: {  # Wares & Economy
        'exact': [
            'Wares Ultimate',
            'TravelingMerchants_v23',
            'Simple Sleep Cot for Wares',
            'Chalk for Wares',
            'Price Balance (TR)',
            'Buying Game',
            'Great Service',
            'Give a Gift',
            'More Merchant Gold',
            'Hilgya the Seamstress for Wares',
            'Korana\'s Mods for Wares',
            'Adventurer Supplies',
        ],
        'contains': ['Wares', 'merchant']
    },
    3: {  # Magic Ecosystem
        'exact': [
            'MultiEnchant',
            'Adjustable Enchantment Capacity',
            'Bigger Enchant Pools and Constant Effect',
            'MM - Cast-On-Swing Enchantments',
            'Enchant Drain - MWSE',
            'Enchantment Services Redone',
            'The Spell Tomes',
            'Poison Crafting',
        ],
        'contains': ['enchant', 'spell', 'magic']
    },
    4: {  # Ashfall Ecosystem
        'contains': ['Ashfall', 'Tea', 'tea', 'camping', 'Bushcrafting', 'bushcraft', 'Vvardenfell Ablutions', 'Fishing', 'Gardening', 'Bakery', 'Yurt Crafting', 'Replica Crafting']
    },
    5: {  # Quest/Dialogue Overhauls (MEC & extended cut)
        'exact': [
            'Morrowind Extended Cut',
            'Fate of Morrowind',
        ],
        'contains': ['Extended Cut', 'MEC ']
    },
    6: {  # Character/Gameplay Systems
        'exact': [
            'Combat Enhanced',
            'Stealth Improved',
            'Nimble Armor',
            'Skillful Sneaking',
            'Pickpocket',
            'Sneaky Strike',
            'Distraction',
            'Lua Lockbashing',
            'Masked Helmets',
            'Talking Matters',
            'SmoothTalker',
            'Somewhat Passive Healthy Wildlife',
            'Return of the King - Karstaag',
            'Daily Training',
            'Update AI Faster',
            'Abot Gameplay tweaks',
            'Abot Slo Mo',
            'Slo Mo',
            'Modernized 1st Person',
            'Sneak Beneath',
            'Skoomaesthesia',
            'Creatures and Critters',
            'LDM - Context Matters',
        ],
        'contains': ['Combat', 'Stealth', 'gameplay', 'Speechcraft', 'perks', 'training']
    },
    7: {  # Worldspace Expansions (location/quest mods: ROHT, TOTSP, Doors, Vivec, locations, dungeons)
        'contains': [
            'Rise of House Telvanni', 'ROHT',
            'Sadrith Mora',
            'Tel Aruhn',
            'Tel Branora',
            'Tel Mora',
            'Tel Mawia',
            'Telvanni',
            'Doors of Oblivion',
            'The Devil\'s Doorstep',
            'The Dream is the Door',
            'Solstheim - Tomb',
            'TOTSP',
            'Vivec',
            'Arena',
            'Library of Vivec',
            'Ministry',
            'Baar Dau',
            'Meteorite',
            'Balmora',
            'White Suran',
            'Suran',
            'Caldera',
            'Ald\'ruhn',
            'Gnisis',
            'Maar Gan',
            'Khuul',
            'Dagon Fel',
            'Molag Mar',
            'Pelagiad',
            'Ebonheart',
            'Seyda Neen',
            'Raven Rock',
            'Dunmer Stronghold',
            'Daedric Shrine',
            'Web of Mephala',
            'Dwemer Legacy',
            'Vennin',
            'overhaul',
            'Tomb Replacer',
            'Expanded',
            'Redaynia',
            'Gray North',
            'Ashlands',
            'forbidden',
            'forbidden',
            'Concept Art',
            'Valley of Wind',
            'Ashfront',
            'Kogoruhn',
            'Mamaea',
            'Berandas',
            'Koal Cave',
            'Ibar-Dad',
            'Pulk',
            'Mannammu',
            'Abernanit',
            'Punabi',
            'Addamasartus',
            'Ghostfence',
            'Forgotten Wastes',
            'Aldmeri Towers',
            'Balmirak',
            'Ancestral Tomb',
            'Gluhwein',
            'Secret Trading Hub',
            'Seyda Neen Player Home',
            'Swamp Stump',
            'Newer Gnaar Mok',
            'Secrets of Crystal City',
            'Tribal Unmourned',
            'Graht Morrowind',
            'Provincial Bath',
            'Tales and Tallows',
            'OAAB Pelagiad',
            'Waters of His Glory',
            'Bustling Vivec',
            'Palace',
            'Passage of Prayers',
            'Lively Black Shalk',
            'Lore Accurate Arena',
            'Skywind Arena',
            'Foreign Quarter Market',
            'Lighthouse',
            'Akulakhan',
            'Moriel',
            'Dune Balmora',
            'Pillow Mage',
            'Bathhouse',
            'Caius Cosades',
            'South Wall',
            'Boat Service',
            'Gildergreen',
            'Guilds Expanded',
            'Patch Project',
            'Ashlander Traders',
            'Blue Kanet',
            'Gravemarket',
            'Odai',
            'St Meris',
            'Crafting Houses',
            'Hanging Gardens',
            'Haven - Suran',
            'Oran Manor',
            'Stylish Suran',
            'Flowery Bench',
            'Suran Placement',
            'Heart Kneads',
            'Marandus',
            'Bal Foyen',
            'Daifathom',
            'Helnim',
            'Housepod',
            'Karthwasten',
            'Crimson Watch',
            'Nerevar\'s Pocket',
            'Cluttered Cozy',
            'Ruined Molag Mar',
            'Light Addon',
            'Sload',
            'Slavers',
            'Sloadic',
            'Transports',
            'Concept Arts plantations',
            'Mudcrab Island',
            'Orange Narsis',
            'Waterfall House',
            'Bell Towers',
            'Real Furniture',
            'Immersive Mournhold',
            'Almalexia',
            'Yul Marshee',
            'Clockwork City',
            'Dunirai',
            'Investigations at Tel',
            'Mysterious Affair',
            'Sotha Sil',
            'Templar',
            'Dissident Priests',
            'Imperial Dwemer',
            'Imperial Employment',
            'Barristers Guild',
            'Astrologian\'s Guild',
            'Fives Toes',
            'Brother Junipers Twin Lamps',
            'Clockwork Hamlet',
            'Iceholme',
            'Search White Wave',
            'Mage Tower',
            'Landscape Overhaul',
            'Thirsk Expanded',
        ]
    },
    8: {  # Player Homes
        'exact': [
            'Property in Town',
            'The Banshee',
        ],
        'contains': ['player home', 'Player home', 'House for Sale', 'Manor', 'Retreat', 'Sanctuary']
    },
    9: {  # Sixth House & Tong
        'contains': [
            'Sixth House',
            'Morag Tong',
            'Tong',
            'Tong Boat',
            'Camonna Tong',
            'Mephala',
            'Amulet',
            'Dark Brotherhood',
        ]
    },
    10: {  # Visual Mods (Textures, shaders, glow, lighting, clothing, animation)
        'contains': [
            'Glowing', 'Glow',
            'Retexture', 'Retex',
            'water', 'Water',
            'shader', 'Shader',
            'Lighting',
            'Darkness',
            'Light',
            'Armor',
            'Clothes', 'clothes',
            'Robes',
            'Body',
            'Face', 'Head',
            'Hair',
            'Animation',
            'meshes', 'Mesh',
            'normal', 'Normal',
            'Parallax',
            'PBR',
            'Underw',
            'Sky',
            'Bloom',
            'Weather',
            'Cloud',
            'Haze',
            'Flame',
            'Corals',
            'Mushroom',
            'Tree',
            'Groundcover',
            'Waterfall',
            'Lantern',
            'Glyphs',
            'Floor',
            'Wall',
            'Texture',
            'HD',
            'upscale',
            'Upscale',
            'Guar',
            'Silt',
            'Cliff',
            'Lantern',
            'Rune',
            'Skull',
            'Crate',
            'Barrels',
            'Stone',
            'Rock',
            'Herb',
            'Herbalism',
            'Atlas',
            'Bottle',
            'Glassware',
            'Bracelet',
            'Jewelry',
            'Rings',
            'Jewelry',
            'Daedric',
            'Armor texture',
            'Divine',
            'Indoril',
            'Dwemer',
            'Hlaalu',
            'Magister',
            'Shimmerene',
            'Mage Robes',
            'Sheogorad',
            'Grove Ben\'Abi',
            'Dress',
            'Gown',
            'Jean',
            'Trench',
            'Nightshade',
            'Wearables',
            'Locket',
            'Blank Uniques',
            'Portrait',
            'Necromancer',
            'Skeleton Key',
            'Parasol',
            'Cursor',
            'Icon',
            'Menu',
            'UI',
        ]
    },
    11: {  # Master Data Packs (VERY BOTTOM)
        'exact': [
            'Tamriel_Data',
            'OAAB_Data',
            'SOV_Data',
            'Tamriel Rebuilt',
            'Project Cyrodiil',
            'Skyrim Home Of The Nords',
            'Solstheim - Tomb of the Snow Prince',
            'Waters of Morrowind',
        ],
        'contains': [
            '_Data',
            'Herbert lib',
            'Doors of Oblivion Fully Patched',
            'Doors of Oblivion Missing',
            'Doors of Oblivion Additional',
            'Greater Dwemer Ruins',
            'Onion - Layered',
            'An Addendum to Tamrielic Lore Data',
            'Seph\'s Library',
            'Tamriel Rebuilt',
            'TR Factions',
            'Bloodmoon',
            'Tribunal',
        ]
    }
}

def categorize_mod(mod_name):
    """Determine which section a mod belongs to. Return section number or 6 (default: Gameplay)."""
    mod_stripped = mod_name.replace('+', '').strip()
    
    for section in sorted(SECTION_KEYWORDS.keys()):
        keywords = SECTION_KEYWORDS[section]
        
        # Check exact matches first
        if 'exact' in keywords:
            for exact in keywords['exact']:
                if mod_stripped == exact:
                    return section
        
        # Check contains matches
        if 'contains' in keywords:
            for keyword in keywords['contains']:
                if keyword.lower() in mod_stripped.lower():
                    return section
    
    # Default: Gameplay Systems categorization
    # Some mods fit better in this section if not matched elsewhere
    return 6

# Read file
with open("c:\\Games\\Steam\\steamapps\\common\\Morrowind\\modlist_working.txt", 'r', encoding='utf-8') as f:
    lines = f.readlines()

header = lines[0]
mods = [line.rstrip('\n') for line in lines[1:]]

# Categorize all mods
categorized = {}
for section in range(1, 12):
    categorized[section] = []

for mod in mods:
    section = categorize_mod(mod)
    categorized[section].append(mod)

# Create section headers with separators
section_names = {
    1: "# === SECTION 1: CORE ENGINE PATCHES & FRAMEWORKS ===\n",
    2: "# === SECTION 2: WARES & ECONOMY ===\n",
    3: "# === SECTION 3: MAGIC ECOSYSTEM ===\n",
    4: "# === SECTION 4: ASHFALL ECOSYSTEM ===\n",
    5: "# === SECTION 5: QUEST/DIALOGUE OVERHAULS ===\n",
    6: "# === SECTION 6: CHARACTER/GAMEPLAY SYSTEMS ===\n",
    7: "# === SECTION 7: WORLDSPACE EXPANSIONS ===\n",
    8: "# === SECTION 8: PLAYER HOMES ===\n",
    9: "# === SECTION 9: SIXTH HOUSE & TONG ===\n",
    10: "# === SECTION 10: VISUAL MODS ===\n",
    11: "# === SECTION 11: MASTER DATA PACKS (BOTTOM) ===\n",
}

# Build new file
new_content = [header]
for section in range(1, 12):
    new_content.append(section_names[section])
    for mod in sorted(categorized[section]):  # Sort within each section
        new_content.append(mod + "\n")
    new_content.append("\n")

# Write file
with open("c:\\Games\\Steam\\steamapps\\common\\Morrowind\\modlist_working.txt", 'w', encoding='utf-8') as f:
    f.writelines(new_content)

# Print summary
print(f"✓ Reorganized modlist_working.txt into 11 sections")
for section in range(1, 12):
    count = len(categorized[section])
    print(f"  Section {section}: {count} mods")
print(f"\nTotal: {sum(len(categorized[s]) for s in range(1, 12))} mods")
