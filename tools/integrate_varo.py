
import sys
import re
import os

file_path = r'c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked.txt'
if not os.path.exists(file_path):
    print(f"Error: {file_path} not found.")
    sys.exit(1)

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_content = []
target_line_idx = -1
for i, line in enumerate(lines):
    if line.strip().startswith('130.'):
        target_line_idx = i
        break

if target_line_idx != -1:
    new_mod = [
        '130. Varo Manor.esp\n',
        '* (Note: PLAYER HOME) v3.8 (BCOM Version). Adds a massive player manor in Caldera with a quest to obtain it.\n',
        '* (Note: QUEST) Speak to NPCs in Caldera about "latest rumors" (Level 10+). Speak to Raesaria Varo *before* entering the manor with the key to complete the quest.\n',
        '* (Note: FEATURES) Includes "Book Sorter" (Library 2F) and "Ingredient Sorter" (Alchemy Lab Basement). Visit the basement *before* using the book sorter.\n',
        '* (Note: COMPATIBILITY) BCOM-ready version. Requires OAAB_Data, Tamriel_Data, and Entertainers Plugin.\n'
    ]
    
    new_content = lines[:target_line_idx] + new_mod
    
    current_num = 131
    for line in lines[target_line_idx:]:
        match = re.match(r'^(\d+)(\..*)', line)
        if match:
            new_line = str(current_num) + match.group(2) + '\n'
            new_content.append(new_line)
            current_num += 1
        else:
            new_content.append(line)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(new_content)
    print('Successfully integrated Varo Manor and renumbered.')
else:
    print('Could not find index 130.')
