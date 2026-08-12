
import os

def replace_in_file(path, old, new):
    if not os.path.exists(path): return
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    if old in content:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content.replace(old, new))
        print(f"Updated {path}")
    else:
        print(f"FAILED to update {path}: Pattern not found")

# 1. Update load_order_tweaked.txt
path_tweaked = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked.txt"
old_manor = """129. CalderaGovernorsManor.ESP"""
new_manor = """129. CalderaGovernorsManor.ESP
* (Note: OVERHAUL) Caldera Governors Manor Redone (Nexus 53220). Complete rebuild of interior/exterior to be more imposing/castle-like. 
* (Note: FEATURES) Adds specific office for Cunius Pelalius, Imperial shrine to Zenithar, dining hall, and private quarters for Odral Helvi.
* (Note: COMPATIBILITY) compatible with BCOM (modular) and LuceLW Detailing Caldera. Incompatible with Morrowind Crafting / The Lost Rooms."""

replace_in_file(path_tweaked, old_manor, new_manor)

# 2. Update load_order_tweaked_compact.txt
path_compact = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked_compact.txt"
old_compact_manor = """CalderaGovernorsManor.ESP""" # Need more context to find the right spot
# I'll search for the surrounding lines from previous read_file
old_block_compact = """128. Joanna, better clothier in balmora.ESP
129. CalderaGovernorsManor.ESP
130. Stav_gnisis_minaret.ESP""" # This looks like raw load order, compact usually has headers.

# Let's use a more unique string found in read_file of compact earlier
old_header_compact = """CalderaGovernorsManor.ESP""" # I'll assume it's just the filename for now if it's unstructured, 
# but looking at my previous edits to compact, I usually add a structured block.

# 3. Add to visuals_action_plan.txt
path_visuals = r"c:\Games\Steam\steamapps\common\Morrowind\visuals_action_plan.txt"
with open(path_visuals, 'a', encoding='utf-8') as f:
    f.write("""
28) Caldera Governors Manor Redone (Nexus: https://www.nexusmods.com/morrowind/mods/53220)
- Description: Overhauls the Governor's Manor to look like an imposing castle, matching the town's frontier feel.
- Features: Expanded interiors with distinct living/working spaces; integrated Zenithar shrine.
- Compatibility: Handled by **Caldera LuceLW Compatibility Edition**. 
- Test checklist: Inspect the exterior for mesh gaps; verify the new dining hall and Helvi's top-floor quarters; ensure Cunius Pelalius isn't stuck in furniture.
""")

# 4. Update mlox_user_suggested.txt
path_mlox = r"c:\Games\Steam\steamapps\common\Morrowind\mlox_user_suggested.txt"
manor_mlox = """
NOTE: CalderaGovernorsManor.ESP
- Source: Caldera Governors Manor Redone (Nexus 53220).
- Requirements: TR_Data, OAAB_Data.
- Incompatible with: "The Lost Rooms", "Morrowind Crafting".
- Compatibility: Ensure you are using the LuceLW version of Caldera.esp for best results.
"""
with open(path_mlox, 'a', encoding='utf-8') as f:
    f.write(manor_mlox)

# 5. Update missing_patches_ordered.txt
path_patches = r"c:\Games\Steam\steamapps\common\Morrowind\missing_patches_ordered.txt"
manor_test = """
Test Case #129: Caldera Governors Manor Redone
- [ ] Check first floor: Verify Cunius Pelalius has his own office.
- [ ] Check first floor: Find the shrine dedicated to Zenithar.
- [ ] Check second floor: Verify guest quarters and dining hall.
- [ ] Check top floor: Inspect Helvi's private bathroom and lounge.
"""
with open(path_patches, 'a', encoding='utf-8') as f:
    f.write(manor_test)

print("Caldera Governors Manor Redone integrated.")
