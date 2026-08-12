#!/usr/bin/env python3
"""Analyze redundancies in live documents."""
import re
from collections import Counter
from pathlib import Path

WORKSPACE = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
NEXUS_DB = WORKSPACE / "nexus_id_database.txt"
LOAD_ORDER = WORKSPACE / "load_order_tweaked.txt"

def analyze_nexus_db():
    """Find duplicate Nexus IDs and mod names."""
    ids = []
    entries = []
    
    for line in open(NEXUS_DB, encoding="utf-8", errors="replace"):
        if line.startswith("#") or not line.strip():
            continue
        m = re.search(r'"(\d+)"\s*,\s*"([^"]+)"', line)
        if m:
            nid, name = m.groups()
            ids.append(nid)
            entries.append((nid, name))
    
    dup_ids = {k: v for k, v in Counter(ids).items() if v > 1}
    
    print("=" * 80)
    print("NEXUS_ID_DATABASE.TXT REDUNDANCIES")
    print("=" * 80)
    print(f"\nDuplicate Nexus IDs (same ID, different mod names): {len(dup_ids)}")
    print("\nDetails:")
    for nid in sorted(dup_ids.keys(), key=int):
        count = dup_ids[nid]
        mods = [name for n, name in entries if n == nid]
        print(f"\n  ID {nid} ({count} entries):")
        for name in mods:
            print(f"    - {name}")
    
    return dup_ids, entries

def analyze_load_order():
    """Find duplicate plugins in load order."""
    plugins = []
    seen = set()
    duplicates = []
    
    for line in open(LOAD_ORDER, encoding="utf-8", errors="replace"):
        m = re.match(r"^\d+\.\s+(.+\.(?:esp|esm|esl))", line, re.I)
        if m:
            plug = m.group(1).strip()
            plugins.append(plug)
            if plug.lower() in seen:
                duplicates.append(plug)
            seen.add(plug.lower())
    
    print("\n" + "=" * 80)
    print("LOAD_ORDER_TWEAKED.TXT REDUNDANCIES")
    print("=" * 80)
    print(f"\nTotal plugins: {len(plugins)}")
    print(f"Duplicate plugins (case-insensitive): {len(duplicates)}")
    if duplicates:
        print("\nDuplicates found:")
        for dup in duplicates:
            print(f"  - {dup}")
    else:
        print("\nNo duplicate plugins found.")
    
    return duplicates

def analyze_info_dump():
    """Check for redundant info in nexus_id_database info dump."""
    content = NEXUS_DB.read_text(encoding="utf-8", errors="replace")
    
    # Check for duplicate batch summaries
    batch_pattern = r"- (?:Nexus fetch batch|Random fetch|User-provided|Sync pass|Align pass|Consolidation pass|FILLED)"
    batches = re.findall(batch_pattern, content)
    
    print("\n" + "=" * 80)
    print("INFO DUMP REDUNDANCIES")
    print("=" * 80)
    print(f"\nTotal batch/update entries in info dump: {len(batches)}")
    
    # Check for duplicate mod entries in info dump
    mod_entries = re.findall(r"- ([^(]+) \((\d+)\):", content)
    mod_ids_in_dump = Counter([mid for name, mid in mod_entries])
    dup_in_dump = {k: v for k, v in mod_ids_in_dump.items() if v > 1}
    
    if dup_in_dump:
        print(f"\nMods mentioned multiple times in info dump: {len(dup_in_dump)}")
        for mid, count in sorted(dup_in_dump.items(), key=lambda x: int(x[0])):
            entries = [name for name, m in mod_entries if m == mid]
            print(f"\n  ID {mid} ({count} mentions):")
            for name in entries[:3]:  # Show first 3
                print(f"    - {name[:60]}...")
    else:
        print("\nNo duplicate mod mentions in info dump (this is good).")

def main():
    dup_ids, entries = analyze_nexus_db()
    duplicates = analyze_load_order()
    analyze_info_dump()
    
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"\n1. nexus_id_database.txt: {len(dup_ids)} Nexus IDs with multiple entries")
    print(f"   (This is expected for mods with multiple files/components)")
    print(f"\n2. load_order_tweaked.txt: {len(duplicates)} duplicate plugins")
    print(f"\n3. Most common duplicate IDs:")
    if dup_ids:
        top_5 = sorted(dup_ids.items(), key=lambda x: x[1], reverse=True)[:5]
        for nid, count in top_5:
            mods = [name for n, name in entries if n == nid]
            print(f"   - {nid}: {count} entries ({', '.join(mods[:2])}...)")

if __name__ == "__main__":
    main()
