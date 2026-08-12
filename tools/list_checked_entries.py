#!/usr/bin/env python3
"""List all CHECKED entries and what's missing."""
import re
from pathlib import Path

WORKSPACE = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
LOAD_ORDER = WORKSPACE / "load_order_tweaked.txt"
NEXUS_DB = WORKSPACE / "nexus_id_database.txt"

# Load Nexus IDs from database
db_ids = set()
db_names = {}
with open(NEXUS_DB, encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("#"):
            continue
        m = re.search(r'"(\d+)"\s*,\s*"([^"]+)"', line)
        if m:
            nid, name = m.groups()
            db_ids.add(nid)
            db_names[nid] = name

checked_entries = []
with open(LOAD_ORDER, encoding="utf-8", errors="replace") as f:
    lines = f.readlines()
    for i, line in enumerate(lines, 1):
        if "CHECKED" in line and "no further info" in line.lower():
            # Get plugin name from previous line
            plugin = None
            nexus_id = None
            has_note = False
            
            if i > 1:
                prev_line = lines[i-2].strip()
                plugin_match = re.match(r'^\d+\.\s+(.+\.(?:esp|esm|esl))', prev_line, re.I)
                if plugin_match:
                    plugin = plugin_match.group(1).strip()
            
            # Check if there's a Nexus ID in the note
            nexus_match = re.search(r'\(Nexus:\s*(\d+)\)', line)
            if nexus_match:
                nexus_id = nexus_match.group(1)
            
            # Check if there's any other note content
            note_content = line.strip()
            if len(note_content) > 50:  # Has some content beyond just CHECKED
                has_note = True
            
            checked_entries.append({
                'line': i,
                'plugin': plugin,
                'nexus_id': nexus_id,
                'has_note': has_note,
                'note': note_content[:100] if len(note_content) > 100 else note_content
            })

print("=" * 80)
print(f"CHECKED ENTRIES ANALYSIS ({len(checked_entries)} total)")
print("=" * 80)

# Categorize
with_nexus_id = [e for e in checked_entries if e['nexus_id']]
without_nexus_id = [e for e in checked_entries if not e['nexus_id']]
with_partial_note = [e for e in checked_entries if e['has_note'] and not e['nexus_id']]

print(f"\n1. Entries WITH Nexus ID but still CHECKED: {len(with_nexus_id)}")
print(f"2. Entries WITHOUT Nexus ID: {len(without_nexus_id)}")
print(f"3. Entries with partial notes but no Nexus ID: {len(with_partial_note)}")

print("\n" + "=" * 80)
print("DETAILED LISTING")
print("=" * 80)

print("\n--- ENTRIES WITH NEXUS ID (need description/requirements/compatibility) ---")
for entry in with_nexus_id:
    mod_name = db_names.get(entry['nexus_id'], 'Unknown')
    print(f"\nLine {entry['line']}: {entry['plugin']}")
    print(f"  Nexus ID: {entry['nexus_id']} ({mod_name})")
    print(f"  Missing: Description, requirements, compatibility notes, version info")

print("\n--- ENTRIES WITHOUT NEXUS ID (need ID lookup + info) ---")
for entry in without_nexus_id:
    print(f"\nLine {entry['line']}: {entry['plugin']}")
    print(f"  Missing: Nexus ID, description, requirements, compatibility notes")
    if entry['has_note']:
        print(f"  Partial note: {entry['note']}")

print("\n" + "=" * 80)
print("SUMMARY OF WHAT'S USUALLY MISSING")
print("=" * 80)
print("""
For CHECKED entries, typically missing:

1. Nexus ID (if not present)
   - Need to search Nexus Mods for the mod name
   - Extract from plugin filename or mod folder name

2. Mod Description
   - What the mod does
   - Key features
   - Version number

3. Requirements
   - Dependencies (Tribunal, Bloodmoon, MWSE, MGE XE, etc.)
   - Required mods (OAAB_Data, Tamriel_Data, etc.)

4. Compatibility Notes
   - Conflicts with other mods
   - Patches available
   - Load order requirements

5. Version/Update Info
   - Current version
   - Last update date
   - Known issues

6. Installation Notes
   - Special installation instructions
   - File structure
   - Optional components
""")
