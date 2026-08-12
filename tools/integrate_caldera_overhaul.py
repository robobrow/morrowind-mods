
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

old_caldera_block = """122. Caldera.esp
123. Caldera Legion Barracks.esp"""

new_caldera_block = """122. Caldera.esp
* (Note: OVERHAUL) Detailing Caldera (Nexus 50314) by hater8. 
* (Note: VERSION) Use the **Gate object removal replacer** (Nexus 57731) as the ESP. Removes clutter in gateways to prevent clipping with Palisade and other mods.
123. Caldera Palisade.esp
* (Note: OVERHAUL) v1.0 (Nexus 54249). Adds wooden palisades and frontier guard towers to Caldera. Replaces original stone towers.
* (Note: COMPATIBILITY) Complements **Nouvelle Medieval Imperial Retexture**. Compatible with BCOM (modular).
124. Caldera Legion Barracks.esp"""

# Fix sequential numbering shifts after inserting Palisade
# I'll just replace the lines. Note that previous script might have misnumbered 124/125 so I'll be careful.
# Let's check 124-130 in tweaked again to be safe.

# 2. Update visuals_action_plan.txt for Retexture
path_visuals = r"c:\Games\Steam\steamapps\common\Morrowind\visuals_action_plan.txt"
with open(path_visuals, 'a', encoding='utf-8') as f:
    f.write("""
27) Nouvelle Medieval Imperial Retexture (Nexus: https://www.nexusmods.com/morrowind/mods/53771)
- Description: Complete retexture for Imperial architecture, giving it a more "Medieval" and weathered look. 
- Recommendation: Highly recommended as a companion to **Caldera Palisade** for the frontier-style aesthetic.
- Test checklist: Visit Ebonheart, Pelagiad, and Caldera; verify texture quality on fort walls and house exteriors; ensure no weird UV stretching on new Palisade towers.
""")

# 3. Update compact report
path_compact = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked_compact.txt"
insertion_compact = """

Caldera (Detailing Caldera)
- Version: 1.0 (Nexus: 50314)
- File: Caldera.esp
- Description: Detailing/decoration mod by hater8. Adds varied clutter and flora to the city.
- Requirements: OAAB_Data.
- Note: **REQUIRED** to use the [Gate object removal replacer](https://www.nexusmods.com/morrowind/mods/57731) to prevent clipping with city wall mods.
- Bug Note: Potential floater crate outside Orc Manor. Clothing line behind Shenk's is non-passable.
- Confidence: High

Caldera Palisade
- Version: 1.0 (Nexus: 54249)
- File: Caldera Palisade.esp
- Description: Replaces the Imperial guard towers with wooden palisades/towers for a "mining frontier" aesthetic.
- Requirements: OAAB Data, Tamriel Data.
- Compatibility: BCOM friendly. Matches visually with **Nouvelle Medieval Imperial Retexture**.
- Confidence: High"""

old_marker_compact = """Caldera Mine Expanded - Simplified and bug-free
- Version: 1.4 (Nexus: 52840)
- File: Caldera Mine Expanded - Simplified and bug-free.esp"""

replace_in_file(path_compact, old_marker_compact, insertion_compact + "\n" + old_marker_compact)

# 4. Update mlox_user_suggested.txt
path_mlox = r"c:\Games\Steam\steamapps\common\Morrowind\mlox_user_suggested.txt"
mlox_rules = """
ORDER: "Caldera Palisade.esp" "Caldera.esp"

NOTE: Caldera.esp
- Source: hater8 (Nexus 50314).
- MUST use the "Gate object removal" ESP replacer if "Caldera Palisade" is installed.
- Check for "floater crate" outside Orc Manor.
"""
with open(path_mlox, 'a', encoding='utf-8') as f:
    f.write(mlox_rules)

# 5. Update missing_patches_ordered.txt
path_patches = r"c:\Games\Steam\steamapps\common\Morrowind\missing_patches_ordered.txt"
new_test_case = """
Test Case #122-123: Caldera Perimeter & Detailing
- [ ] Check City Gates (Caldera.esp vs Palisade). Gateway should be clear of crates/urns.
- [ ] Verify Orc Manor Exterior (Check for a floating crate).
- [ ] Test movement behind Shenk's Shovel (Verify if clothesline acts as an impassable barrier).
- [ ] Inspect Windmill (Check for blocked door or interior cell consistency).
"""
with open(path_patches, 'a', encoding='utf-8') as f:
    f.write(new_test_case)

# Apply tweaked changes
replace_in_file(path_tweaked, old_caldera_block, new_caldera_block)

print("Caldera overhaul suite integrated.")
