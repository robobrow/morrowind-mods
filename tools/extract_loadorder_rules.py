"""
Extract mlox ORDER rules relevant to our installed plugins and identify violations.
Reads:
  - Real MO2 loadorder.txt (751 lines)
  - mlox_base.txt (41,749 lines) from BOTH workspace root and mlox subfolder
  - mlox_user_suggested.txt (our custom rules)
Outputs: All ORDER/REQUIRES/CONFLICT/NOTE rules that reference installed plugins,
         plus violation detection.
"""
import re
import os

# Paths
MO2_LOADORDER = r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
MLOX_BASE_ROOT = r"C:\Games\Steam\steamapps\common\Morrowind\mlox_base.txt"
MLOX_BASE_SUBFOLDER = r"C:\Games\Steam\steamapps\common\Morrowind\mlox\mlox_base.txt"
MLOX_USER = r"C:\Games\Steam\steamapps\common\Morrowind\mlox_user_suggested.txt"
OUTPUT = r"C:\Games\Steam\steamapps\common\Morrowind\mlox_rules_analysis.txt"

def read_loadorder():
    """Read real MO2 loadorder.txt and return ordered list of plugins with positions."""
    plugins = []
    with open(MO2_LOADORDER, 'r', encoding='utf-8-sig') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                plugins.append(line.lower())
    return plugins

def build_plugin_index(plugins):
    """Build dict: plugin_name_lower -> position (1-based)."""
    idx = {}
    for i, p in enumerate(plugins):
        idx[p] = i + 1
    return idx

def normalize_esp(name):
    """Normalize plugin name for matching."""
    return name.strip().strip('"').lower()

def parse_mlox_rules(filepath, plugin_index):
    """Parse mlox rules file and extract ORDER/REQUIRES/CONFLICT/NOTE rules referencing installed plugins."""
    if not os.path.exists(filepath):
        return [], []
    
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()
    
    lines = content.split('\n')
    
    # We'll look for [Order] blocks and other rule blocks
    relevant_rules = []
    order_pairs = []  # (plugin_a, plugin_b, line_num, context) meaning A before B
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # Skip empty lines and comments that aren't rule headers
        if not line:
            i += 1
            continue
        
        # Detect rule type
        rule_type = None
        if line.startswith('[Order]'):
            rule_type = 'ORDER'
        elif line.startswith('[Requires]'):
            rule_type = 'REQUIRES'
        elif line.startswith('[Conflict]'):
            rule_type = 'CONFLICT'
        elif line.startswith('[Note]'):
            rule_type = 'NOTE'
        elif line.startswith('[NearStart]'):
            rule_type = 'NEARSTART'
        elif line.startswith('[NearEnd]'):
            rule_type = 'NEAREND'
        
        if rule_type:
            block_start = i
            block_lines = [line]
            i += 1
            
            # Collect the block (until next rule header or empty line pattern)
            plugins_in_block = []
            while i < len(lines):
                bline = lines[i].strip()
                if not bline:
                    # Empty line might end block, but sometimes blocks have gaps
                    # Check if next non-empty line is a new rule header
                    j = i + 1
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    if j < len(lines) and lines[j].strip().startswith('['):
                        break
                    # Otherwise, could be continuation
                    block_lines.append(bline)
                    i += 1
                    continue
                elif bline.startswith('['):
                    break  # New rule block
                elif bline.startswith(';'):
                    block_lines.append(bline)
                    i += 1
                    continue
                else:
                    block_lines.append(bline)
                    # Extract plugin name from the line
                    # Lines might have conditions like: plugin.esp [condition]
                    # Or just: plugin.esp
                    esp_match = re.match(r'^([^;\[]+\.es[pm])', bline, re.IGNORECASE)
                    if esp_match:
                        esp_name = normalize_esp(esp_match.group(1))
                        plugins_in_block.append((esp_name, i + 1))
                    i += 1
            
            # Check if any plugin in this block is in our load order
            installed = [(p, ln) for p, ln in plugins_in_block if p in plugin_index]
            
            if installed:
                # This rule block is relevant to us
                relevant_rules.append({
                    'type': rule_type,
                    'start_line': block_start + 1,
                    'block': '\n'.join(block_lines),
                    'installed_plugins': installed,
                    'all_plugins': plugins_in_block
                })
                
                # For ORDER rules, extract pairs
                if rule_type == 'ORDER':
                    for idx_p in range(len(plugins_in_block) - 1):
                        p_a = plugins_in_block[idx_p][0]
                        p_b = plugins_in_block[idx_p + 1][0]
                        # Only care if at least one is installed
                        if p_a in plugin_index or p_b in plugin_index:
                            order_pairs.append((p_a, p_b, block_start + 1))
        else:
            i += 1
    
    return relevant_rules, order_pairs

def check_violations(order_pairs, plugin_index):
    """Check order pairs against actual load order positions. Return violations."""
    violations = []
    satisfied = []
    missing = []
    
    for p_a, p_b, mlox_line in order_pairs:
        a_pos = plugin_index.get(p_a)
        b_pos = plugin_index.get(p_b)
        
        if a_pos is None and b_pos is None:
            continue  # Neither installed
        
        if a_pos is None:
            missing.append((p_a, p_b, mlox_line, f"{p_a} not installed (should be before {p_b} @ pos {b_pos})"))
            continue
        if b_pos is None:
            missing.append((p_a, p_b, mlox_line, f"{p_b} not installed (should be after {p_a} @ pos {a_pos})"))
            continue
        
        if a_pos > b_pos:
            violations.append((p_a, p_b, mlox_line, a_pos, b_pos))
        else:
            satisfied.append((p_a, p_b, mlox_line, a_pos, b_pos))
    
    return violations, satisfied, missing

def main():
    print("Reading MO2 loadorder.txt...")
    plugins = read_loadorder()
    print(f"  Found {len(plugins)} plugins")
    
    plugin_index = build_plugin_index(plugins)
    
    all_rules = []
    all_order_pairs = []
    
    # Parse both mlox_base files and user suggested
    for label, path in [
        ("mlox_base (root)", MLOX_BASE_ROOT),
        ("mlox_base (subfolder)", MLOX_BASE_SUBFOLDER),
        ("mlox_user_suggested", MLOX_USER),
    ]:
        print(f"\nParsing {label}: {path}")
        if not os.path.exists(path):
            print(f"  FILE NOT FOUND, skipping")
            continue
        rules, pairs = parse_mlox_rules(path, plugin_index)
        print(f"  Found {len(rules)} relevant rule blocks, {len(pairs)} order pairs")
        for r in rules:
            r['source'] = label
        all_rules.extend(rules)
        all_order_pairs.extend(pairs)
    
    # Deduplicate order pairs (same pair from root and subfolder)
    seen_pairs = set()
    unique_pairs = []
    for p in all_order_pairs:
        key = (p[0], p[1])
        if key not in seen_pairs:
            seen_pairs.add(key)
            unique_pairs.append(p)
    
    print(f"\nTotal unique order pairs: {len(unique_pairs)}")
    
    # Check violations
    violations, satisfied, missing_plugin = check_violations(unique_pairs, plugin_index)
    
    print(f"\n=== RESULTS ===")
    print(f"VIOLATIONS: {len(violations)}")
    print(f"SATISFIED: {len(satisfied)}")
    print(f"MISSING PLUGINS: {len(missing_plugin)}")
    
    # Write output
    with open(OUTPUT, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("MLOX LOAD ORDER ANALYSIS - VIOLATIONS AND RULES\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"Plugins in MO2 loadorder.txt: {len(plugins)}\n")
        f.write(f"Total relevant rule blocks found: {len(all_rules)}\n")
        f.write(f"Total unique order pairs: {len(unique_pairs)}\n\n")
        
        # === VIOLATIONS ===
        f.write("=" * 80 + "\n")
        f.write(f"VIOLATIONS ({len(violations)} found)\n")
        f.write("These plugins are in the WRONG ORDER per mlox rules\n")
        f.write("=" * 80 + "\n\n")
        
        for p_a, p_b, mlox_line, pos_a, pos_b in sorted(violations, key=lambda x: abs(x[3]-x[4]), reverse=True):
            f.write(f"  VIOLATION: {p_a} (pos {pos_a}) should load BEFORE {p_b} (pos {pos_b})\n")
            f.write(f"    Distance: {pos_a - pos_b} positions wrong | mlox line: {mlox_line}\n\n")
        
        # === SATISFIED ===
        f.write("\n" + "=" * 80 + "\n")
        f.write(f"SATISFIED ORDER RULES ({len(satisfied)} rules OK)\n")
        f.write("=" * 80 + "\n\n")
        
        for p_a, p_b, mlox_line, pos_a, pos_b in satisfied:
            f.write(f"  OK: {p_a} (pos {pos_a}) before {p_b} (pos {pos_b}) | mlox line: {mlox_line}\n")
        
        # === MISSING ===
        f.write("\n" + "=" * 80 + "\n")
        f.write(f"RULES WITH MISSING PLUGINS ({len(missing_plugin)} entries)\n")
        f.write("One plugin in the rule pair is not installed\n")
        f.write("=" * 80 + "\n\n")
        
        for p_a, p_b, mlox_line, note in missing_plugin:
            f.write(f"  {note} | mlox line: {mlox_line}\n")
        
        # === ALL RELEVANT RULES (detailed) ===
        f.write("\n\n" + "=" * 80 + "\n")
        f.write("ALL RELEVANT RULE BLOCKS (detailed)\n")
        f.write("=" * 80 + "\n\n")
        
        for rule in all_rules:
            f.write(f"--- {rule['type']} [{rule['source']}] (line {rule['start_line']}) ---\n")
            installed_names = [p for p, _ in rule['installed_plugins']]
            f.write(f"Installed plugins in this rule: {', '.join(installed_names)}\n")
            f.write(rule['block'] + "\n\n")
        
        # === REQUIRES RULES ===
        f.write("\n" + "=" * 80 + "\n")
        f.write("REQUIRES RULES (plugins that need other plugins)\n")
        f.write("=" * 80 + "\n\n")
        
        for rule in all_rules:
            if rule['type'] == 'REQUIRES':
                f.write(f"[{rule['source']}] line {rule['start_line']}:\n")
                f.write(rule['block'] + "\n\n")
        
        # === CONFLICT RULES ===
        f.write("\n" + "=" * 80 + "\n")
        f.write("CONFLICT RULES (plugins that conflict with each other)\n")
        f.write("=" * 80 + "\n\n")
        
        for rule in all_rules:
            if rule['type'] == 'CONFLICT':
                f.write(f"[{rule['source']}] line {rule['start_line']}:\n")
                f.write(rule['block'] + "\n\n")
        
        # === NOTE RULES ===
        f.write("\n" + "=" * 80 + "\n")
        f.write("NOTE RULES (informational)\n")
        f.write("=" * 80 + "\n\n")
        
        for rule in all_rules:
            if rule['type'] == 'NOTE':
                f.write(f"[{rule['source']}] line {rule['start_line']}:\n")
                f.write(rule['block'] + "\n\n")
    
    print(f"\nFull analysis written to: {OUTPUT}")

if __name__ == '__main__':
    main()
