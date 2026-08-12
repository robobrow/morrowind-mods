#!/usr/bin/env python3
"""
Extract all mlox rules from mlox_base.txt relevant to the user's load order.
Searches both the workspace mlox_base.txt and the mlox\data\mlox_base.txt (the larger one).
"""

import re
import os

# Paths
WORKSPACE = r"c:\Games\Steam\steamapps\common\Morrowind"
LOADORDER = r"c:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"

# mlox files to search (find them)
MLOX_FILES = []
for root, dirs, files in os.walk(WORKSPACE):
    for f in files:
        if f == "mlox_base.txt":
            fp = os.path.join(root, f)
            MLOX_FILES.append(fp)

# Also check the user suggested file
USER_RULES = os.path.join(WORKSPACE, "mlox_user_suggested.txt")

# Read load order
with open(LOADORDER, 'r', encoding='utf-8') as f:
    loadorder_lines = [l.strip() for l in f if l.strip() and not l.startswith('#')]

# Build a set of plugin names (case-insensitive)
plugins = set()
plugins_lower = {}
for p in loadorder_lines:
    plugins.add(p)
    plugins_lower[p.lower()] = p

print(f"=== User has {len(plugins)} plugins in load order ===\n")

# Find the largest mlox_base.txt
print("=== mlox_base.txt files found ===")
for fp in MLOX_FILES:
    size = os.path.getsize(fp)
    print(f"  {fp} => {size:,} bytes")

# Use the largest one
if MLOX_FILES:
    main_mlox = max(MLOX_FILES, key=lambda x: os.path.getsize(x))
else:
    print("ERROR: No mlox_base.txt found!")
    exit(1)

print(f"\nUsing: {main_mlox} ({os.path.getsize(main_mlox):,} bytes)")

# Read the main mlox file
with open(main_mlox, 'r', encoding='utf-8', errors='replace') as f:
    mlox_lines = f.readlines()

print(f"Total lines: {len(mlox_lines)}\n")

# Build search patterns from plugins
# We'll search for each plugin name (without extension for broader catching, and with extension for exact)
search_terms = set()
for p in plugins:
    search_terms.add(p.lower())
    # Also add the base name without extension
    base = os.path.splitext(p)[0].lower()
    if len(base) > 3:  # avoid very short names
        search_terms.add(base)

# Key specific patterns to search for
extra_patterns = [
    "ROHT", "LGNPC", "Uvirith", "Ashfall", "TeaMod", "Better Bodies", "Better Clothes",
    "Better Robes", "MacKom", "Weapon Sheathing", "Improved Inns", "Entertainers Expanded",
    "TLAD", "True Lights", "L.O.L", "Diverse Khajiit", "Bustling Vivec", "Concept art palace",
    "Doors of Oblivion", "Morrowind Extended Cut", "Julan", "Brother Juniper", "Twin Lamps",
    "Merged Objects", "Glowing Flames", "MidnightOil", "Flora Glow", "Cutting Room Floor",
    "Holidays Across", "Magical Missions", "Therana", "Legacy of the Blades", "Property in Town",
    "Zafirbel", "Rocky West Gash", "Caldera", "WhiteSuran", "Atmospheric Delights",
    "Nine Barriers", "DD_Caldera", "Expansion Delay", "Corrupted Crime", "Awful Alchemy",
    "Broken Barter", "Elegant Enchant", "Lucky Lockpicking", "Mighty Magic", "Perfect Pickpocket",
    "Rapid Running", "Shining Skills", "Trappy Traps", "Remastered Rebalance",
    "Sotha Sil Expanded", "Tomb of The Snow Prince", "TOTSP", "STOTSP", "Tamriel_Data",
    "TR_Mainland", "OAAB_Data", "Patch for Purists", "Expansion Delay", "Rise of House Telvanni",
    "Morrowind Crafting", "Varo Manor", "book-jackets", "Book Jackets", "Idle Talk",
    "Magicka Expanded", "AreaEffectArrows", "master_index", "LeFemmArmor", "Imperial Factions",
    "Tribunal Rebalance", "Bloodmoon Rebalance", "OAAB Scrolls", "Relic Hunter",
    "Landscape Waterfall", "XE Sky Variation", "Shipyard", "Guard Diversity",
    "Moriel", "Balmora Guilds", "Odai", "OLOB", "Gravemarket", "Reclaim Gnisis",
    "Tel Branora", "Tel Morgana", "Tel Eurus", "OAAB_Tel Mora", "OAAB Market",
    "GDR_MasterFile", "AFFresh", "Cyr_Main", "Sky_Main", "Graht Morrowind",
    "Expanded Loot", "AATL_Data", "SOV_Data", "Wares", "RoaringArena",
    "MW_Children", "Sadrith Mora", "Ashfront", "BT_Whitewolf",
    "Sixth House", "KogoruhnExpanded", "Mamaea Awakened",
    "Morag Tong", "Memento Mori", "Fate of Morrowind"
]

for ep in extra_patterns:
    search_terms.add(ep.lower())

# Now search the mlox file for rule blocks
# Rules start with [Order], [Conflict], [Requires], [Note], [NearStart], [NearEnd], [Patch]
# We need to find which lines mention our plugins and extract the full rule block

def find_rule_block(lines, match_line_idx):
    """Given a line index where a match was found, find the full rule block it belongs to."""
    # Search backwards for the rule type header
    start = match_line_idx
    rule_type = None
    for i in range(match_line_idx, max(0, match_line_idx - 30), -1):
        line = lines[i].strip()
        m = re.match(r'^\[(Order|Conflict|Requires|Note|NearStart|NearEnd|Patch)\]', line, re.IGNORECASE)
        if m:
            rule_type = m.group(1)
            start = i
            break
    
    if rule_type is None:
        # Try further back
        for i in range(max(0, match_line_idx - 30), max(0, match_line_idx - 60), -1):
            line = lines[i].strip()
            m = re.match(r'^\[(Order|Conflict|Requires|Note|NearStart|NearEnd|Patch)\]', line, re.IGNORECASE)
            if m:
                rule_type = m.group(1)
                start = i
                break
    
    # Search forward for the end of the block (next rule header or double blank line or section header)
    end = match_line_idx
    for i in range(match_line_idx + 1, min(len(lines), match_line_idx + 40)):
        line = lines[i].strip()
        if re.match(r'^\[(Order|Conflict|Requires|Note|NearStart|NearEnd|Patch)\]', line, re.IGNORECASE):
            end = i - 1
            break
        if re.match(r'^;;\s*@', line):  # Section header
            end = i - 1
            break
        end = i
    
    return start, end, rule_type

# Find all matching lines
print("=" * 80)
print("SEARCHING FOR RULES MATCHING USER'S PLUGINS...")
print("=" * 80)

# Track found rules to deduplicate
found_rules = {}  # (start, end) -> (rule_type, block_text)

for line_idx, line in enumerate(mlox_lines):
    line_lower = line.lower()
    for term in search_terms:
        if term in line_lower:
            # Check if this line is within a rule block
            start, end, rule_type = find_rule_block(mlox_lines, line_idx)
            if rule_type and (start, end) not in found_rules:
                block = ''.join(mlox_lines[start:end+1])
                found_rules[(start, end)] = (rule_type, block, start+1)  # +1 for 1-based
            break  # Don't need to match multiple terms on same line

# Categorize rules
order_rules = []
conflict_rules = []
requires_rules = []
note_rules = []
other_rules = []

for (start, end), (rule_type, block, line_num) in sorted(found_rules.items()):
    entry = (line_num, block.strip())
    if rule_type.lower() == 'order':
        order_rules.append(entry)
    elif rule_type.lower() == 'conflict':
        conflict_rules.append(entry)
    elif rule_type.lower() == 'requires':
        requires_rules.append(entry)
    elif rule_type.lower() == 'note':
        note_rules.append(entry)
    else:
        other_rules.append(entry)

# Filter to only rules that ACTUALLY reference at least one of our plugins (exact match)
def rule_references_our_plugins(block_text):
    """Check if a rule block references at least one of our actual plugins."""
    block_lower = block_text.lower()
    for p in plugins:
        p_lower = p.lower()
        if p_lower in block_lower:
            return True
        # Also check without extension
        base = os.path.splitext(p)[0].lower()
        # Use word boundary-like check
        if base in block_lower:
            return True
    return False

# Output
OUTPUT_FILE = os.path.join(WORKSPACE, "mlox_rules_report.txt")

with open(OUTPUT_FILE, 'w', encoding='utf-8') as out:
    out.write("=" * 100 + "\n")
    out.write("MLOX RULES REPORT - Extracted from mlox_base.txt\n")
    out.write(f"Source: {main_mlox}\n")
    out.write(f"User plugins: {len(plugins)}\n")
    out.write(f"Total rule blocks found: {len(found_rules)}\n")
    out.write("=" * 100 + "\n\n")
    
    # ===== ORDER RULES =====
    out.write("=" * 80 + "\n")
    out.write("## ORDER RULES (plugin A must load before plugin B)\n")
    out.write("=" * 80 + "\n\n")
    count = 0
    for line_num, block in order_rules:
        if rule_references_our_plugins(block):
            count += 1
            out.write(f"--- [Line {line_num}] ---\n")
            out.write(block + "\n\n")
    out.write(f"\nTotal ORDER rules found: {count}\n\n")
    
    # ===== REQUIRES RULES =====
    out.write("=" * 80 + "\n")
    out.write("## REQUIRES RULES (plugin A requires plugin B)\n")
    out.write("=" * 80 + "\n\n")
    count = 0
    for line_num, block in requires_rules:
        if rule_references_our_plugins(block):
            count += 1
            out.write(f"--- [Line {line_num}] ---\n")
            out.write(block + "\n\n")
    out.write(f"\nTotal REQUIRES rules found: {count}\n\n")
    
    # ===== CONFLICT RULES =====
    out.write("=" * 80 + "\n")
    out.write("## CONFLICT RULES (plugins that conflict)\n")
    out.write("=" * 80 + "\n\n")
    count = 0
    for line_num, block in conflict_rules:
        if rule_references_our_plugins(block):
            count += 1
            out.write(f"--- [Line {line_num}] ---\n")
            out.write(block + "\n\n")
    out.write(f"\nTotal CONFLICT rules found: {count}\n\n")
    
    # ===== NOTE RULES =====
    out.write("=" * 80 + "\n")
    out.write("## NOTE RULES (informational)\n")
    out.write("=" * 80 + "\n\n")
    count = 0
    for line_num, block in note_rules:
        if rule_references_our_plugins(block):
            count += 1
            out.write(f"--- [Line {line_num}] ---\n")
            out.write(block + "\n\n")
    out.write(f"\nTotal NOTE rules found: {count}\n\n")
    
    # ===== OTHER RULES =====
    if other_rules:
        out.write("=" * 80 + "\n")
        out.write("## OTHER RULES (NearStart, NearEnd, Patch, etc.)\n")
        out.write("=" * 80 + "\n\n")
        count = 0
        for line_num, block in other_rules:
            if rule_references_our_plugins(block):
                count += 1
                out.write(f"--- [Line {line_num}] ---\n")
                out.write(block + "\n\n")
        out.write(f"\nTotal OTHER rules found: {count}\n\n")

print(f"\nReport written to: {OUTPUT_FILE}")
print(f"ORDER rules: {len([1 for _, b in order_rules if rule_references_our_plugins(b)])}")
print(f"REQUIRES rules: {len([1 for _, b in requires_rules if rule_references_our_plugins(b)])}")
print(f"CONFLICT rules: {len([1 for _, b in conflict_rules if rule_references_our_plugins(b)])}")
print(f"NOTE rules: {len([1 for _, b in note_rules if rule_references_our_plugins(b)])}")
print(f"OTHER rules: {len([1 for _, b in other_rules if rule_references_our_plugins(b)])}")

# ===== PART 2: Check user rules file =====
print("\n" + "=" * 80)
print("CHECKING mlox_user_suggested.txt...")
print("=" * 80)

if os.path.exists(USER_RULES):
    with open(USER_RULES, 'r', encoding='utf-8', errors='replace') as f:
        user_lines = f.readlines()
    print(f"User rules file has {len(user_lines)} lines")
    
    with open(OUTPUT_FILE, 'a', encoding='utf-8') as out:
        out.write("\n\n" + "=" * 100 + "\n")
        out.write("## USER SUGGESTED RULES (mlox_user_suggested.txt)\n")
        out.write("=" * 100 + "\n\n")
        
        # Find all rule blocks in user file
        user_found = {}
        for line_idx, line in enumerate(user_lines):
            line_lower = line.lower()
            for term in search_terms:
                if term in line_lower:
                    start, end, rule_type = find_rule_block(user_lines, line_idx)
                    if rule_type and (start, end) not in user_found:
                        block = ''.join(user_lines[start:end+1])
                        user_found[(start, end)] = (rule_type, block, start+1)
                    break
        
        for (start, end), (rule_type, block, line_num) in sorted(user_found.items()):
            out.write(f"--- [{rule_type}] [Line {line_num}] ---\n")
            out.write(block.strip() + "\n\n")
        
        out.write(f"\nTotal user rules found: {len(user_found)}\n")
    
    print(f"User rules found: {len(user_found)}")
else:
    print("User rules file not found!")

# ===== PART 3: VIOLATION CHECK =====
print("\n" + "=" * 80)
print("CHECKING FOR LOAD ORDER VIOLATIONS...")
print("=" * 80)

# Build load order index (position)
lo_index = {}
for i, p in enumerate(loadorder_lines):
    lo_index[p.lower()] = i

def check_order_violation(block_text):
    """Parse an [Order] block and check if the user's load order violates it."""
    violations = []
    # Extract plugin names from the block (lines that look like plugin filenames)
    lines = block_text.split('\n')
    rule_plugins = []
    for line in lines:
        line = line.strip()
        # Skip comment lines, rule headers, conditions
        if not line or line.startswith(';') or line.startswith('[') or line.startswith('\t!') or line.startswith('\t ') or line.startswith('	'):
            if line.startswith('\t') and (line.strip().endswith('.esp') or line.strip().endswith('.esm') or line.strip().endswith('.ESP') or line.strip().endswith('.ESM')):
                # It's an indented plugin name (part of condition)
                pass
            continue
        # Check if it looks like a plugin filename
        if line.endswith('.esp') or line.endswith('.ESP') or line.endswith('.esm') or line.endswith('.ESM'):
            # Remove any trailing comments
            plugin = line.split(';')[0].split('\t')[0].strip()
            if plugin:
                rule_plugins.append(plugin)
    
    # Check order pairs
    for i in range(len(rule_plugins)):
        for j in range(i+1, len(rule_plugins)):
            p1 = rule_plugins[i].lower()
            p2 = rule_plugins[j].lower()
            # Handle version patterns
            p1_match = None
            p2_match = None
            for lp in lo_index:
                if p1.replace('<ver>', '') in lp or p1 == lp:
                    p1_match = lp
                if p2.replace('<ver>', '') in lp or p2 == lp:
                    p2_match = lp
            
            if p1_match and p2_match:
                if lo_index[p1_match] > lo_index[p2_match]:
                    violations.append(f"  VIOLATION: '{plugins_lower.get(p1_match, p1_match)}' (pos {lo_index[p1_match]}) should load BEFORE '{plugins_lower.get(p2_match, p2_match)}' (pos {lo_index[p2_match]})")
    
    return violations

with open(OUTPUT_FILE, 'a', encoding='utf-8') as out:
    out.write("\n\n" + "=" * 100 + "\n")
    out.write("## LOAD ORDER VIOLATIONS\n")
    out.write("=" * 100 + "\n\n")
    
    total_violations = 0
    for (start, end), (rule_type, block, line_num) in sorted(found_rules.items()):
        if rule_type.lower() == 'order' and rule_references_our_plugins(block):
            violations = check_order_violation(block)
            if violations:
                total_violations += len(violations)
                out.write(f"--- Rule at line {line_num} ---\n")
                out.write(block.strip()[:200] + "...\n" if len(block) > 200 else block.strip() + "\n")
                for v in violations:
                    out.write(v + "\n")
                out.write("\n")
    
    out.write(f"\nTotal violations found: {total_violations}\n")

print(f"Total violations: {total_violations}")
print(f"\nFull report at: {OUTPUT_FILE}")
