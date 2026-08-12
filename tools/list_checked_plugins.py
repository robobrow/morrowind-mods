#!/usr/bin/env python3
"""List all plugins in load_order_tweaked.txt that have 'CHECKED – no further info found'."""
import re
from pathlib import Path

P = Path(r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked.txt")
text = P.read_text(encoding="utf-8", errors="replace")
lines = text.splitlines()
# Plugin line: "N. Name.esp" or "N. Name.esm" etc
plug_re = re.compile(r"^(\d+)\.\s+(.+\.(?:esp|esm|esl))\s*$", re.I)
checked = []
n_checked_lines = 0
for i, line in enumerate(lines):
    if "CHECKED" not in line or "no further info found" not in line:
        continue
    n_checked_lines += 1
    if i == 0:
        continue
    prev = lines[i - 1].strip()
    m = plug_re.match(prev)
    if m:
        num, plug = m.groups()
        checked.append((num, plug.strip()))
    elif n_checked_lines <= 3:
        print("SKIP prev:", repr(prev[:70]))
print("CHECKED lines:", n_checked_lines, "| Parsed plugins:", len(checked))
for n, p in checked[:25]:
    print(f"{n}\t{p}")
if len(checked) > 25:
    print("...")
    for n, p in checked[-10:]:
        print(f"{n}\t{p}")
