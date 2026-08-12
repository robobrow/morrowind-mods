#!/usr/bin/env python3
"""Insert *(Note: CHECKED – no further info found.) after plugin lines that have no * (Note)."""
import re
from pathlib import Path

P = Path(r"c:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked.txt")
CHECKED = "* (Note: CHECKED – no further info found.)"

def main():
    raw = P.read_text(encoding="utf-8", errors="replace")
    lines = raw.split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        # Plugin line without inline note: "N. Name.esp" or "N. Name.ESP" (no " - (Note:" on same line)
        is_plugin = re.match(r"^\d+\.\s+.+\.(?:esp|esm|esl)\s*$", line, re.I) and " - (Note:" not in line
        if is_plugin:
            j = i + 1
            has_note = False
            while j < len(lines):
                n = lines[j]
                if n.strip().startswith("* (Note") or n.strip().startswith("* (CONFLICT)") or n.strip().startswith("* (REQUIRED)"):
                    has_note = True
                    break
                if re.match(r"^\d+\.\s+", n) or n.strip().startswith("---") or (n.strip() and not n.strip().startswith("*")):
                    break
                j += 1
            out.append(line)
            if not has_note:
                out.append(CHECKED)
        else:
            out.append(line)
        i += 1
    P.write_text("\n".join(out), encoding="utf-8")
    print("Done.")

if __name__ == "__main__":
    main()
