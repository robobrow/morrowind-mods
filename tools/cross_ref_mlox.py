import re
import os

def fnmatch_wildcard(pattern, string):
    """Simple wildcard matching for mlox patterns like *.esp or Mod Name*.esp"""
    if not pattern: return False
    # Convert mlox-style wildcard (*) to regex (.*)
    regex_pattern = re.escape(pattern).replace(r'\*', '.*')
    try:
        return re.match(f"^{regex_pattern}$", string, re.IGNORECASE) is not None
    except:
        return False

def run_audit():
    priority_file = r'c:\Games\Steam\steamapps\common\Morrowind\mo2_left_pane_priority_full.txt'
    mlox_file = r'c:\Games\Steam\steamapps\common\Morrowind\mlox\mlox_base.txt'
    output_file = r'c:\Games\Steam\steamapps\common\Morrowind\mlox_cross_reference.txt'

    if not os.path.exists(priority_file) or not os.path.exists(mlox_file):
        print("Required files missing.")
        return

    # 1. Parse our current list
    our_mods = [] # List of (index, name)
    with open(priority_file, 'r', encoding='utf-8') as f:
        for line in f:
            # Match line like: 0001 | Mod Name
            match = re.search(r'^(\d+)\s*\|\s*(.+)', line)
            if match:
                idx = int(match.group(1))
                name = match.group(2).strip().lower()
                # Strip formatting
                name = name.replace('**', '').replace('*', '')
                our_mods.append((idx, name))

    print(f"Loaded {len(our_mods)} mods from priority list.")

    # 2. Parse MLOX rules
    violations = []
    current_order = []
    in_order_block = False

    with open(mlox_file, 'r', encoding='latin-1') as f:
        for line in f:
            line_raw = line.strip()
            if not line_raw or line_raw.startswith(';'):
                continue
            
            # Start of a new block
            if line_raw.lower().startswith('['):
                # Process the order block we just finished
                if in_order_block and len(current_order) > 1:
                    present = []
                    for rule_pattern in current_order:
                        # Find all mods in our list that match this pattern
                        matches = []
                        for idx, our_mod in our_mods:
                            if fnmatch_wildcard(rule_pattern, our_mod):
                                matches.append((idx, our_mod, rule_pattern))
                        
                        if matches:
                            present.append(matches)
                    
                    if len(present) > 1:
                        for i in range(len(present)):
                            for j in range(i + 1, len(present)):
                                for mod_i in present[i]:
                                    for mod_j in present[j]:
                                        if mod_i[0] > mod_j[0]:
                                            violations.append(f"'{mod_j[1]}' should be BEFORE '{mod_i[1]}' (Rule: {mod_j[2]} -> {mod_i[2]})")

                # State update
                if line_raw.lower().startswith('[order]'):
                    in_order_block = True
                    current_order = []
                else:
                    in_order_block = False
                continue

            if in_order_block:
                line_clean = line_raw.split(';')[0].strip()
                if line_clean:
                    current_order.append(line_clean)

    # 3. Output results
    with open(output_file, 'w', encoding='utf-8') as f:
        if not violations:
            f.write("No major MLOX base rule violations found in asset priority list.\n")
            print("No violations found.")
        else:
            f.write("Asset Priority Violations (Suggested Left Pane Adjustments):\n")
            f.write("========================================================\n")
            f.write("These rules are extracted from mlox_base.txt [Order] blocks.\n\n")
            unique_violations = sorted(list(set(violations)))
            for v in unique_violations:
                f.write(f"- {v}\n")
            print(f"Found {len(unique_violations)} unique violations.")

if __name__ == "__main__":
    run_audit()
