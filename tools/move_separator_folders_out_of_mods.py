#!/usr/bin/env python3
"""
Move the 15 non-CAPS separator FOLDERS out of Mods so MO2 stops adding them.

** Close MO2 completely before running. **
If you get PermissionError, run PowerShell or cmd as Administrator, then:
  cd "C:\\Games\\Steam\\steamapps\\common\\Morrowind"
  python move_separator_folders_out_of_mods.py

MO2 scans C:\\Games\\Morrowind mods\\Mods and treats each folder as a mod.
Those separator folders are why they keep reappearing in modlist.txt when MO2 saves.

We move them to: <Morrowind install>\\SeparatorsRemovedBackup
"""
from pathlib import Path
import shutil

MODS = Path(r"C:\Games\Morrowind mods\Mods")
BACKUP = Path(r"C:\Games\Steam\steamapps\common\Morrowind\SeparatorsRemovedBackup")

FOLDERS_TO_MOVE = [
    "Visuals_separator",
    "User Interface_separator",
    "Sound_separator",
    "Quests Guilds Factions_separator",
    "Places_separator",
    "Model Retextures_separator",
    "Meshes_separator",
    "Lighting_separator",
    "Items_separator",
    "Gameplay_separator",
    "Fixes_separator",
    "Extras_separator",
    "Experimental_separator",
    "Dependencies, Resources, & New Lands_separator",
    "Core Files_separator",
]


def main():
    if not MODS.is_dir():
        print(f"Mods dir not found: {MODS}")
        return
    BACKUP.mkdir(parents=True, exist_ok=True)
    moved = []
    for name in FOLDERS_TO_MOVE:
        src = MODS / name
        if not src.is_dir():
            print(f"Skip (not found): {name}")
            continue
        dest = BACKUP / name
        if dest.exists():
            print(f"Skip (already in backup): {name}")
            continue
        try:
            src.rename(dest)
        except OSError:
            shutil.copytree(src, dest)
            shutil.rmtree(src)
        moved.append(name)
        print(f"Moved: {name}")
    print(f"\nMoved {len(moved)} separator folders to {BACKUP}")
    print("Close MO2, then run remove_non_caps_separators.py on modlist.txt, then reopen MO2.")


if __name__ == "__main__":
    main()
