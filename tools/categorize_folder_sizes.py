#!/usr/bin/env python3
"""categorize_folder_sizes.py
List top-level folders and select Data Files subfolders, categorize them into:
- 3rd party mods
- 3rd party tools
- everything else
and print sizes.
"""
from pathlib import Path
import os

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")

# Define categories by folder name or path prefix
THIRD_PARTY_MODS = [
    'Mopy',
    'reshade-shaders',
    'Data Files/MWSE',
    'Data Files/MWSE/mods',
    'Mopy/Extras'
]
THIRD_PARTY_TOOLS = [
    'mlox',
    'mwedit',
    'mge3',
    'tes3cmd',
    'mcpatch',
    'MWUninstall',
    'plox.exe',
    'plox_gui.exe',
    'mgeHost64.exe'
]

# Helper to compute size of a path

def size_of_path(p: Path):
    total = 0
    if not p.exists():
        return 0
    if p.is_file():
        try:
            return p.stat().st_size
        except Exception:
            return 0
    for dirpath, dirnames, filenames in os.walk(p):
        for fn in filenames:
            try:
                total += (Path(dirpath) / fn).stat().st_size
            except Exception:
                continue
    return total


def human(n):
    mb = n / 1024 / 1024
    gb = n / 1024 / 1024 / 1024
    if gb >= 1:
        return f"{n} bytes ({gb:.2f} GB)"
    return f"{n} bytes ({mb:.2f} MB)"


def categorize():
    categories = {'3rd_party_mods': [], '3rd_party_tools': [], 'everything_else': []}

    # collect top-level entries
    for entry in sorted(ROOT.iterdir()):
        rel = entry.relative_to(ROOT)
        key = str(rel).replace('\\','/')
        s = size_of_path(entry)
        assigned = False
        # check mods
        for p in THIRD_PARTY_MODS:
            if key == p or key.startswith(p + '/'):
                categories['3rd_party_mods'].append((key, s))
                assigned = True
                break
        if assigned:
            continue
        for p in THIRD_PARTY_TOOLS:
            # tools could be files at root or folders
            if key == p or key.startswith(p + '/') or key.lower().startswith(p.lower()):
                categories['3rd_party_tools'].append((key, s))
                assigned = True
                break
        if assigned:
            continue
        # special: check if Data Files subfolders that look like mods/tools
        if key == 'Data Files':
            # include selected subfolders
            for sub in ['MWSE','MWSE/mods','Video','textures','Fonts']:
                subp = Path('Data Files') / sub
                ssub = size_of_path(ROOT / subp)
                # decide category
                if sub.startswith('MWSE'):
                    categories['3rd_party_mods'].append((str(subp), ssub))
                else:
                    categories['everything_else'].append((str(subp), ssub))
        else:
            categories['everything_else'].append((key, s))

    return categories


def main():
    cats = categorize()
    total_all = 0
    for k in cats:
        print(f"### {k}:")
        ssum = 0
        for name, s in sorted(cats[k], key=lambda x:-x[1]):
            print(f"- {name:40} {human(s)}")
            ssum += s
        total_all += ssum
        print(f"Total {k}: {human(ssum)}\n")
    print(f"Combined total scanned: {human(total_all)}")

if __name__ == '__main__':
    main()
