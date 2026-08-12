#!/usr/bin/env python3
"""Remove the 15 non-CAPS category separators from Kado modlist.txt."""
from pathlib import Path

MODLIST = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\modlist.txt")

TO_REMOVE = [
    "-Visuals_separator",
    "-User Interface_separator",
    "-Sound_separator",
    "-Quests Guilds Factions_separator",
    "-Places_separator",
    "-Model Retextures_separator",
    "-Meshes_separator",
    "-Lighting_separator",
    "-Items_separator",
    "-Gameplay_separator",
    "-Fixes_separator",
    "-Extras_separator",
    "-Experimental_separator",
    "-Dependencies, Resources, & New Lands_separator",
    "-Core Files_separator",
]

def main():
    lines = MODLIST.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    removed = []
    out = []
    for line in lines:
        stripped = line.rstrip("\n\r")
        if stripped in TO_REMOVE:
            removed.append(stripped)
            continue
        out.append(line)
    MODLIST.write_text("".join(out), encoding="utf-8")
    print(f"Removed {len(removed)} lines: {removed[:3]}..." if len(removed) > 3 else f"Removed {removed}")
    print(f"Wrote {MODLIST}")

if __name__ == "__main__":
    main()
