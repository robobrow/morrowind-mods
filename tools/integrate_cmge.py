import re
import os

def update_load_order():
    file_path = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked.txt"
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # Define the mods to move into the suite (in desired order)
    mod_names = [
        "OAAB Better Caldera Interiors.ESP",
        "Heleran_Replacer_Quest_418_v1_3.esp",
        "Caldera.esp",
        "Caldera Palisade.esp",
        "Tamrielic Treasures_Caldera Shop.ESP",
        "Caldera Legion Barracks.esp",
        "Caldera Mages Guild Expanded.ESP",
        "CalderaGovernorsManor.ESP",
        "Varo Manor.esp"
    ]
    
    # Identify blocks by the mod name line
    def get_block_by_name(lines, name):
        start_idx = -1
        for i, line in enumerate(lines):
            if re.search(fr"^\d+(\.\d+)*\.\s+{re.escape(name)}", line.strip(), re.IGNORECASE):
                start_idx = i
                break
        if start_idx == -1: return None, -1, -1
        
        end_idx = start_idx + 1
        while end_idx < len(lines):
            if re.match(r"^\d+(\.\d+)*\.", lines[end_idx].strip()):
                break
            if lines[end_idx].strip().startswith("*") or lines[end_idx].strip() == "":
                end_idx += 1
            else:
                break
        return lines[start_idx:end_idx], start_idx, end_idx

    blocks = {}
    for name in mod_names:
        content, s, e = get_block_by_name(lines, name)
        if content:
            blocks[name] = (content, s, e)
        else:
            print(f"Warning: Could not find mod '{name}'")

    if not blocks:
        print("No Caldera mods found to group.")
        return

    # Now remove all these from the lines (in reverse order of start index)
    found_blocks_info = sorted(blocks.values(), key=lambda x: x[1], reverse=True)
    for b_content, s_idx, e_idx in found_blocks_info:
        del lines[s_idx:e_idx]

    # Find insertion point (where the first Caldera mod was)
    insert_pos = min(b[1] for b in found_blocks_info)
    
    # Reassemble the suite
    new_suite = []
    for name in mod_names:
        if name in blocks:
            new_suite.extend(blocks[name][0])
    
    # Insert the new suite
    for i, line in enumerate(reversed(new_suite)):
        lines.insert(insert_pos, line)
        
    # Finally, renumber EVERYTHING from 1 to N
    output_lines = []
    current_num = 1
    started_mods = False
    for line in lines:
        stripped = line.strip()
        # Look for anything like "123. ", "123.4 ", "123.4. ", etc at start
        mod_match = re.match(r"^(\d+[\d\.]*)\s+(.*\.es[pm])", stripped, re.I)
        
        if mod_match:
            started_mods = True
            # Build the new clean line "N. Filename.esp"
            mod_filename = mod_match.group(2)
            # Remove any leading numbers/dots that were accidentally left in the filename
            mod_filename = re.sub(r"^[\d\.\s]+", "", mod_filename)
            new_line = f"{current_num}. {mod_filename}\n"
            output_lines.append(new_line)
            current_num += 1
        elif started_mods and stripped.startswith("*"):
            output_lines.append(line)
        elif not started_mods:
            output_lines.append(line)
        elif stripped == "":
            output_lines.append(line)
        else:
            # If it doesn't match the mod pattern but we are in the mod section, 
            # might be a non-esp header.
            output_lines.append(line)

    with open(file_path, "w", encoding="utf-8") as f:
        f.writelines(output_lines)
    
    print(f"Successfully regrouped Caldera Suite and renumbered load order.")

if __name__ == "__main__":
    update_load_order()
