
import os

def move_line_and_update(path, target_line_start, new_pos_item_start, new_content):
    if not os.path.exists(path): return
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    target_idx = -1
    for i, line in enumerate(lines):
        if line.strip().startswith(target_line_start):
            target_idx = i
            break
    
    if target_idx == -1:
        print(f"Could not find target {target_line_start}")
        return

    # Extract the block (the line and its notes)
    # Assumes notes start with *
    block = [lines[target_idx]]
    k = target_idx + 1
    while k < len(lines) and lines[k].strip().startswith('*'):
        block.append(lines[k])
        k += 1
    
    # Remove from old position
    for _ in range(len(block)):
        lines.pop(target_idx)
    
    # Find new position
    new_idx = -1
    for i, line in enumerate(lines):
        if line.strip().startswith(new_pos_item_start):
            # We want to insert AFTER this mod's block
            new_idx = i + 1
            while new_idx < len(lines) and lines[new_idx].strip().startswith('*'):
                new_idx += 1
            break
            
    if new_idx == -1:
        print(f"Could not find insertion point {new_pos_item_start}")
        return
        
    # Insert new content instead of old block
    lines.insert(new_idx, new_content)
    
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print(f"Moved and updated {target_line_start} in {path}")

path_tweaked = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked.txt"

priory_new_content = """175. Caldera Priory.esp
* (Note: QUEST/DUNGEON) v2.2 (Nexus 52898). Diablo-inspired horror dungeon with 17 cells, 10 quests, and 2 unique boss encounters.
* (Note: ORDER) MUST load after 'BCOM Rocky West Gash.esp' to preserve exterior cell naming script (West Gash -3,3). 
* (Note: ASSETS) v2.0+ uses OAAB Crypt tile set. HD textures (v1.0.1) and Normal Maps (OpenMW) available separately. 
* (Note: DIFFICULTY) Recommended level 20+. Torches and Levitation required for full exploration.
"""

move_line_and_update(path_tweaked, "134. Caldera Priory.ESP", "173. Luminous Lanes West Gash - BCOM - Caldera Mine.esp", priory_new_content)

# 2. Update load_order_tweaked_compact.txt
path_compact = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked_compact.txt"
# Remove existing entry if it exists (it was probably a stub) and add a full one.
# I'll append to the Caldera section.
priory_compact = """

Caldera Priory and the Depths of Blood and Bone
- Version: 2.2 (Nexus: 52898)
- File: Caldera Priory.esp
- Description: Massive Diablo-inspired horror overhaul/dungeon. Adds the Priory (initially in ruins) and a 17-cell crypt complex. Includes voice acting, custom music, and unique artifacts.
- Requirements: OAAB_Data, Tamriel_Data.
- MCP Patch: Enable "Scripted music uninterruptible".
- Recommendation: Place late in load order. If using BCOM Rocky West Gash, you MUST use the provided patched ESP and load it BEFORE this mod.
- Note: This mod renames exterior cell (-3,3). Loading other cell-edits after it will break the restoration script.
- Difficulty: Level 20+; Levitation and light sources mandatory.
- Confidence: High"""

with open(path_compact, 'a', encoding='utf-8') as f:
    f.write(priory_compact)

# 3. Update mlox_user_suggested.txt
path_mlox = r"c:\Games\Steam\steamapps\common\Morrowind\mlox_user_suggested.txt"
priory_rules = """
ORDER: "BCOM Rocky West Gash.esp" "Caldera Priory.esp"

NOTE: Caldera Priory.esp
- v2.2 (Nexus 52898).
- Critical: Do not let other mods load after this that revert the name of West Gash cell -3,3. 
- Ensure you have regenerated Distant Land with the "Include large interiors" option.
- Recommended levels 20+. Use torches instead of Night-Eye for immersion.
"""
with open(path_mlox, 'a', encoding='utf-8') as f:
    f.write(priory_rules)

# 4. Update missing_patches_ordered.txt
path_patches = r"c:\Games\Steam\steamapps\common\Morrowind\missing_patches_ordered.txt"
priory_test = """
Test Case #175: Caldera Priory (v2.2)
- [ ] Talk to NPCs in Caldera about "Caldera Priory" to start the quest.
- [ ] Visit cell -3,3 and verify the cell name is correctly set (required for scripts).
- [ ] Verify HD texture quality (if using v1.0.1) and lighting atmosphere.
- [ ] Confirm no clipping with BCOM Rocky West Gash (if using provided patch).
"""
with open(path_patches, 'a', encoding='utf-8') as f:
    f.write(priory_test)

print("Caldera Priory integration complete.")
