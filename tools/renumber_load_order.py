import re
import os

def renumber_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    new_lines = []
    counter = 1
    
    # Regex to match lines starting with a number followed by a dot (e.g., "123. ", "123.1. ", etc.)
    # We want to capture the mod name after the number and dot.
    pattern = re.compile(r"^\d+(\.\d+)*\.\s+(.*)")

    for line in lines:
        match = pattern.match(line.strip())
        if match:
            mod_name = match.group(2)
            new_lines.append(f"{counter}. {mod_name}\n")
            counter += 1
        else:
            new_lines.append(line)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)

if __name__ == "__main__":
    target = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked.txt"
    if os.path.exists(target):
        renumber_file(target)
        print(f"Renumbered {target} successfully.")
    else:
        print(f"Error: {target} not found.")
