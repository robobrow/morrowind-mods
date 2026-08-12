
import os
import re

# Paths
MODLIST_PATH = r"c:\Games\Steam\steamapps\common\Morrowind\modlist.txt"
PRIORITY_PATH = r"c:\Games\Steam\steamapps\common\Morrowind\mo2_left_pane_priority_full.txt"

# Defined Separators (Priority ID -> Name)
SEPARATORS = {
    1: "CORE & RESOURCES",
    11: "WORLDSPACE OVERHAUL",
    69: "ENGINE & PATCHES",
    79: "EXPANSIONS (SOLSTHEIM)",
    117: "AUDIO & AMBIENCE",
    163: "OPTIMIZATION & MESHES",
    191: "EFFECTS & ANIMATIONS",
    207: "GAMEPLAY SYSTEMS",
    309: "CREATURES & CHARACTER",
    331: "LIGHTING & ATMOSPHERE",
    363: "HIGH-RES ASSETS",
    403: "INTERIORS & DUNGEONS",
    414: "VVARDENFELL - WILDERNESS",
    462: "VVARDENFELL - VIVEC & BALMORA",
    509: "VVARDENFELL - NORTH & WEST",
    525: "ASHLANDS & RED MOUNTAIN",
    531: "AZURA'S COAST",
    539: "TELVANNI ISLES",
    614: "MOURNHOLD & TRIBUNAL",
    621: "SHEOGORAD & DAGON FEL",
    642: "GRAPHICS - SHADERS & MGE XE",
    659: "CHARACTER - APPAREL & FACES",
    697: "QUESTS & CONTENT",
    732: "IMMERSION & EXTRAS",
    766: "FINAL PATCHES & COMPATIBILITY"
}

def clean_mod_name(name):
    # Remove priority prefix if present "0001 | "
    if "|" in name:
        name = name.split("|", 1)[1]
    # Remove markdown bolding
    name = name.replace("**", "")
    # Remove leading/trailing whitespace
    return name.strip()

def get_modlist_data():
    with open(MODLIST_PATH, 'r', encoding='utf-8') as f:
        return f.readlines()

def get_priority_map():
    priority_map = {}
    with open(PRIORITY_PATH, 'r', encoding='utf-8') as f:
        for line in f:
            match = re.match(r"(\d{4}) \| (.+)", line)
            if match:
                pid = int(match.group(1))
                name = clean_mod_name(match.group(2))
                priority_map[pid] = name
    return priority_map

def apply_separators():
    modlist = get_modlist_data()
    p_map = get_priority_map()
    
    # 1. Clean existing separators
    modlist = [line for line in modlist if "_separator" not in line.lower()]
    
    # 2. Prepare Separator Insertion Points
    # We want to insert the separator ABOVE the mod with the specified ID in the UI.
    # In modlist.txt, lower Priority IDs are at the BOTTOM.
    # So for ID 1, we find where mod 1 is and insert AFTER it in the file.
    
    for pid, sep_name in sorted(SEPARATORS.items(), reverse=True):
        mod_name = p_map.get(pid)
        if not mod_name:
            continue
            
        # Find mod in modlist
        inserted = False
        for i, line in enumerate(modlist):
            if mod_name.lower() in line.lower():
                # For MO2, separators at the bottom of the list (Low Priority) should be at the bottom of modlist.txt
                # If we want a category to wrap mods 1-10, we put separator above mod 1.
                # In modlist.txt, mod 1 is at index N, mod 10 is at index N-10.
                # In UI:
                # [CORE]
                # Mod 1
                # Mod 2
                # In modlist.txt:
                # Mod 2
                # Mod 1
                # -CORE_separator
                
                modlist.insert(i + 1, f"-{sep_name}_separator\n")
                inserted = True
                print(f"Inserted [{sep_name}] after {mod_name}")
                break
        
        if not inserted:
            print(f"Could not find mod: {mod_name} for separator {sep_name}")

    with open(MODLIST_PATH, 'w', encoding='utf-8') as f:
        f.writelines(modlist)

if __name__ == "__main__":
    apply_separators()
