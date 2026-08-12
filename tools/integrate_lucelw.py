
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
old_tweaked = """122. Caldera.esp
* (Note: OVERHAUL) Detailing Caldera (Nexus 50314) by hater8. 
* (Note: VERSION) Use the **Gate object removal replacer** (Nexus 57731) as the ESP. Removes clutter in gateways to prevent clipping with Palisade and other mods.
123. Caldera Palisade.esp"""

new_tweaked = """122. Caldera.esp
* (Note: OVERHAUL) Detailing Caldera (Nexus 50314) by hater8. 
* (Note: VERSION) Use the **LuceLW Compatibility Edition** (Nexus 47224) as the ESP. Heavily edited for compatibility with Palisade, Sara Shenk (#399), and Gov Manor Redone (#129).
123. Caldera Palisade.esp"""

replace_in_file(path_tweaked, old_tweaked, new_tweaked)

# 2. Update load_order_tweaked_compact.txt
path_compact = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked_compact.txt"
old_compact = """Caldera (Detailing Caldera)
- Version: 1.0 (Nexus: 50314)
- File: Caldera.esp
- Description: Detailing/decoration mod by hater8. Adds varied clutter and flora to the city.
- Requirements: OAAB_Data.
- Note: **REQUIRED** to use the [Gate object removal replacer](https://www.nexusmods.com/morrowind/mods/57731) to prevent clipping with city wall mods."""

new_compact = """Caldera (Detailing Caldera)
- Version: 1.1 (LuceLW Version - Nexus: 47224)
- File: Caldera.esp
- Description: Detailing/decoration mod by hater8. Adds varied clutter and flora to the city.
- Requirements: OAAB_Data.
- Note: **REQUIRED** to use the [LuceLW Compatibility Edition](https://www.nexusmods.com/morrowind/mods/47224) ESP. Resolves conflicts with Caldera Palisade, Sara Shenk, and Governors Manor Redone."""

replace_in_file(path_compact, old_compact, new_compact)

# 3. Update mlox_user_suggested.txt
path_mlox = r"c:\Games\Steam\steamapps\common\Morrowind\mlox_user_suggested.txt"
old_mlox = """NOTE: Caldera.esp
- Source: hater8 (Nexus 50314).
- MUST use the "Gate object removal" ESP replacer if "Caldera Palisade" is installed."""

new_mlox = """NOTE: Caldera.esp
- Source: hater8 (Nexus 50314).
- MUST use the "LuceLW Compatibility Edition" (Nexus 47224) ESP replacer.
- Ensures compatibility with: Caldera Palisade, Sara Shenk, Wishesmaster, and Governors Manor Redone."""

replace_in_file(path_mlox, old_mlox, new_mlox)

# 4. Update missing_patches_ordered.txt
path_patches = r"c:\Games\Steam\steamapps\common\Morrowind\missing_patches_ordered.txt"
replace_in_file(path_patches, "Check City Gates (Caldera.esp vs Palisade)", "Check City Gates (Caldera LuceLW vs Palisade)")

print("Caldera LuceLW Compatibility Edition integrated.")
