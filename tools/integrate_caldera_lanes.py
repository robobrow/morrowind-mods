
import os

def update_file(path, old_text, new_text):
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    if old_text in content:
        new_content = content.replace(old_text, new_text)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Updated {path}")
    else:
        print(f"Old text not found in {path}")

# 1. Update load_order_tweaked.txt
# Insert Caldera Mine Expanded after Caldera Wells
path_tweaked = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked.txt"
old_tweaked_caldera = """141. Caldera Well.ESP
142. Seyda Neen Well.ESP"""

new_tweaked_caldera = """141. Caldera Well.ESP
142. Caldera Mine Expanded - Simplified and bug-free.esp
* (Note: OVERHAUL) v1.4. Scenic-only overhaul of the mine. Removes buggy quests/scripts. Integrated OAAB assets and OpenMW compatible.
143. Seyda Neen Well.ESP"""

update_file(path_tweaked, old_tweaked_caldera, new_tweaked_caldera)

# Insert Luminous Lanes after Rocky West Gash
old_tweaked_lanes = """171. BCOM Rocky West Gash.esp
* (Note: LANDSCAPE) v1.2 by RandomPal/Tewidewi. Adds massive rocks/cliffs to the West Gash. Optimized 'Maximum Compatibility' version with NO land edits (navmesh/vertex only).
* (Note: ASSETS) Use 'Vanilla Friendly Rocks' (1Mac) for optimal performance and look.
* (Note: NAVIGATION) Hotfixed in v1.2: River Samsi is now fully navigable; Gnisis doorway clipping fixed.
172. Waterfalls Tweaks.esp"""

new_tweaked_lanes = """171. BCOM Rocky West Gash.esp
* (Note: LANDSCAPE) v1.2 by RandomPal/Tewidewi. Adds massive rocks/cliffs to the West Gash. Optimized 'Maximum Compatibility' version with NO land edits (navmesh/vertex only).
* (Note: ASSETS) Use 'Vanilla Friendly Rocks' (1Mac) for optimal performance and look.
* (Note: NAVIGATION) Hotfixed in v1.2: River Samsi is now fully navigable; Gnisis doorway clipping fixed.
172. Luminous lanes of the West Gash.esp
* (Note: WORLD) v1.2 by tewidewi. Adds lanterns and landmarks to West Gash roads (Ascadian Isles to Balmora, Caldera to Ald'ruhn/Khuul).
* (Note: COMPATIBILITY) Does not change terrain; compatible with town overhauls. Overhauls Fields of Kummu.
173. Luminous Lanes West Gash - BCOM - Caldera Mine.esp
* (Note: PATCH) Katya's Patch (v1.0). Bridges Luminous Lanes with BCOM, Rocky West Gash, and Caldera Mine Expanded. Essential for proper object placement in the West Gash corridor.
174. Waterfalls Tweaks.esp"""

update_file(path_tweaked, old_tweaked_lanes, new_tweaked_lanes)

# 2. Update load_order_tweaked_compact.txt
path_compact = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked_compact.txt"
old_compact_marker = """PTR Weapons and Armor on Vvardenfell
- Version: 2.1.1 (Nexus: 53686)"""

insertion_compact = """

Caldera Mine Expanded - Simplified and bug-free
- Version: 1.4 (Nexus: 52840)
- File: Caldera Mine Expanded - Simplified and bug-free.esp
- Description: Scenic-only edit of the classic mine overhaul. Removes all quests, scripts, and dialogue to provide a stable, bug-free aesthetic upgrade.
- Requirements: Bloodmoon, Tribunal, OAAB_Data.
- Compatibility: 100% OpenMW compatible.
- Confidence: High

Luminous Lanes of Vvardenfell (West Gash)
- Version: 1.2 (Nexus: 53517)
- File: Luminous lanes of the West Gash.esp
- Description: Inspired by Skyrim's Lux Via. Adds lanterns and landmarks to the roads between Ebonheart and Khuul.
- Requirements: OAAB Data, Tamriel Data, Vanilla Friendly West Gash Tree Replacer.
- Note: This specific file is chosen for compatibility with the current West Gash overhaul focus.
- Conflict: Overhauls the Fields of Kummu area; verify if other Kummu mods are present.
- Patch: REQUIRES **Luminous Lanes West Gash - BCOM - Caldera Mine.esp** when used with Rocky West Gash and Caldera Mine Expanded.
- Confidence: High"""

update_file(path_compact, old_compact_marker, old_compact_marker + insertion_compact)

# 3. Update mlox_user_suggested.txt
path_mlox = r"c:\Games\Steam\steamapps\common\Morrowind\mlox_user_suggested.txt"
lane_rules = """
ORDER: "Luminous lanes of the West Gash.esp" "Luminous Lanes West Gash - BCOM - Caldera Mine.esp"
ORDER: "Caldera Mine Expanded - Simplified and bug-free.esp" "Luminous Lanes West Gash - BCOM - Caldera Mine.esp"

NOTE: Luminous lanes of the West Gash.esp
- If using Rocky West Gash and BCOM, the Katya patch "Luminous Lanes West Gash - BCOM - Caldera Mine" is MANDATORY to prevent floating lanterns.
"""

with open(path_mlox, 'a', encoding='utf-8') as f:
    f.write(lane_rules)

# 4. Update missing_patches_ordered.txt
path_patches = r"c:\Games\Steam\steamapps\common\Morrowind\missing_patches_ordered.txt"
new_test_case = """
Test Case #142: Caldera Mine Expanded - Simplified
- [ ] Verify entrance exterior (No floating statics).
- [ ] Enter mine and check for OAAB assets (Cranes/Doors).
- [ ] Confirm absence of "exploding mine" scripts from the original mod.

Test Case #173: Luminous Lanes West Gash Patch
- [ ] Travel road from Caldera to Ald'ruhn.
- [ ] Check for clipping between Rocky West Gash cliffs and Luminous Lane lanterns.
- [ ] Verify Fields of Kummu for object density/clipping.
"""
with open(path_patches, 'a', encoding='utf-8') as f:
    f.write(new_test_case)

print("All files updated successfully.")
