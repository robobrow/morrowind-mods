#!/usr/bin/env python3
"""analyze_untracked.py
Compute sizes of untracked (git ls-files --others --exclude-standard) files
and recommend .gitignore patterns for large files that don't appear to be 3rd-party mods/tools.
"""
import os
import subprocess
from pathlib import Path

ROOT = Path.cwd()

# Folders we consider "third-party tools/mods" and should be kept tracked by default
THIRD_PARTY_FOLDERS = [
    'Mopy', 'mge3', 'mlox', 'reshade-shaders', 'mwedit', 'Data Files/MWSE', 'tes3cmd', 'mcpatch'
]

# Size threshold to consider "large" (bytes)
LARGE_THRESHOLD = 5 * 1024 * 1024  # 5 MB


def is_third_party(p: Path):
    # True if path is under one of the known third-party folders
    for t in THIRD_PARTY_FOLDERS:
        try:
            if (ROOT / t) in p.parents or str(p).startswith(t):
                return True
        except Exception:
            continue
    return False


def human(n):
    mb = n / 1024 / 1024
    if mb < 1024:
        return f"{mb:.2f} MB"
    return f"{mb/1024:.2f} GB"


def main():
    p = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard', '-z'], stdout=subprocess.PIPE, check=True)
    files = [f for f in p.stdout.decode('utf-8', 'surrogateescape').split('\0') if f]

    entries = []
    for f in files:
        path = Path(f)
        try:
            st = path.stat()
            size = st.st_size
        except Exception:
            size = 0
        entries.append((f, size))

    entries.sort(key=lambda x: -x[1])

    total = sum(s for _, s in entries)
    print(f"Untracked files count: {len(entries)}")
    print(f"Untracked total size: {total} bytes ({human(total)})\n")

    print("Top large untracked files (>= 5 MB):")
    large = []
    for f, s in entries:
        if s >= LARGE_THRESHOLD:
            third = is_third_party(Path(f))
            print(f"- {f} : {s} bytes ({human(s)}) -- third_party={third}")
            large.append((f, s, third))
    if not large:
        print("  (none)\n")
    else:
        print()

    # Recommend ignore patterns for large non 3rd-party files
    rec = []
    for f, s, third in large:
        if not third:
            # suggest ignoring by basename or parent dir depending on location
            p = Path(f)
            if p.parent == ROOT:
                rec.append('/' + p.name)
            elif p.parts[0] == 'Data Files':
                rec.append('/Data Files/' + p.name)
            else:
                rec.append('/' + str(p.parent) + '/')

    if rec:
        print("Recommended .gitignore entries for large non-third-party files:")
        for r in sorted(set(rec)):
            print(r)
    else:
        print("No recommended ignores were found (all large files appear to be third-party or small).")

if __name__ == '__main__':
    main()
