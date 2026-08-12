"""
Fix sequential numbering in load_order_tweaked.txt.
Lines matching 'NUMBER. plugin/note' are renumbered 1, 2, 3, ... in order.
"""
import re

path = r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked.txt"

with open(path, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Pattern: line starts with digits, period, space (the numbered load order entries)
pattern = re.compile(r"^(\d+)\.\s+(.*)$")
counter = 0
out = []

for line in lines:
    m = pattern.match(line)
    if m:
        counter += 1
        out.append(f"{counter}. {m.group(2)}\n")
    else:
        out.append(line)

with open(path, "w", encoding="utf-8", newline="") as f:
    f.writelines(out)

print(f"Renumbered {counter} entries in load_order_tweaked.txt")
