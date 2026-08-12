#!/usr/bin/env python3
"""
Scan modlist (Kado), find readmes in Mods/downloads, extract COMPATIBILITY,
REQUIREMENTS, CONFLICTS, NOTES, LOAD ORDER. Output structured data for
updating live docs. NO SORTING - fill missing info only.
"""
from __future__ import annotations

import os
import re
import json
from pathlib import Path

KADO_MODLIST = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\modlist.txt")
MODS_DIR = Path(r"C:\Games\Morrowind mods\Mods")
DOWNLOADS_DIR = Path(r"C:\Games\Morrowind mods\downloads")
OUT_JSON = Path(r"c:\Games\Steam\steamapps\common\Morrowind\readme_extracts.json")

# Section headers to extract (case-insensitive)
SECTION_NAMES = [
    "COMPATIBILITY", "COMPATIBILTIY",  # typo variant
    "REQUIREMENTS", "REQUIRES",
    "CONFLICTS", "CONFLICT",
    "NOTES", "NOTE",
    "LOAD ORDER", "LOAD ORDER:", "INSTALL ORDER", "INSTALLATION ORDER",
]
SECTION_PAT = re.compile(
    r"(\b(?:COMPATIBILIT[YI]|REQUIREMENTS?|CONFLICTS?|NOTES?|LOAD\s+ORDER|INSTALL(?:ATION)?\s+ORDER)\s*:?\s*)\n(.*?)(?=\n\s*(?:\b(?:COMPATIBILIT|REQUIREMENTS?|CONFLICTS?|NOTES?|LOAD\s+ORDER|INSTALL|DESCRIPTION|INSTALLATION|CREDITS|CHANGELOG|VERSION)\b|\Z))",
    re.IGNORECASE | re.DOTALL,
)


def parse_modlist(path: Path) -> list[str]:
    mods = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            if "_separator" in line or line.startswith("*DLC:") or line.startswith("*Unmanaged:"):
                continue
            if line.startswith("+") or line.startswith("-"):
                name = line[1:].strip()
                if name and name not in mods:
                    mods.append(name)
    return mods


def find_mod_folder(name: str, mods_dir: Path) -> Path | None:
    """Exact match first; then check if any folder contains name (substring)."""
    candidates = []
    if not mods_dir.is_dir():
        return None
    for c in mods_dir.iterdir():
        if not c.is_dir():
            continue
        if "_separator" in c.name:
            continue
        if c.name == name:
            return c
        if name in c.name or c.name in name:
            candidates.append(c)
    return candidates[0] if len(candidates) == 1 else None


def find_readmes(folder: Path) -> list[Path]:
    found = []
    for root, _, files in os.walk(folder):
        for f in files:
            low = f.lower()
            if "readme" in low or (low.endswith(".txt") and "readme" in root.lower()):
                p = Path(root) / f
                if p.suffix.lower() in (".txt", ".md", "") and "changelog" not in low:
                    found.append(p)
    # Prefer root-level readmes, then Docs/
    def key(p: Path):
        s = str(p)
        if "Docs" in s or "docs" in s:
            return 1
        return 0
    found.sort(key=key)
    return found[:5]  # limit to 5 per mod


def extract_sections(text: str) -> dict[str, str]:
    out = {}
    for m in SECTION_PAT.finditer(text):
        label = m.group(1).strip().rstrip(":").strip()
        content = m.group(2).strip()
        if not content or len(content) < 10:
            continue
        # Normalize key
        key = re.sub(r"\s+", " ", label).upper()
        if "COMPATIBILTI" in key:
            key = "COMPATIBILITY"
        elif "REQUIRES" in key and "REQUIREMENTS" not in key:
            key = "REQUIREMENTS"
        elif "CONFLICT" in key:
            key = "CONFLICTS"
        elif "NOTE" in key:
            key = "NOTES"
        elif "LOAD ORDER" in key or "INSTALL" in key:
            key = "LOAD ORDER"
        if key not in out or len(content) > len(out.get(key, "")):
            out[key] = content[:4000]  # cap size
    return out


def main():
    mods = parse_modlist(KADO_MODLIST)
    results = []
    for name in mods:
        folder = find_mod_folder(name, MODS_DIR)
        if not folder:
            results.append({"mod": name, "folder": None, "readmes": [], "sections": {}})
            continue
        readmes = find_readmes(folder)
        all_text = ""
        for r in readmes:
            try:
                all_text += r.read_text(encoding="utf-8", errors="replace") + "\n\n"
            except Exception:
                pass
        sections = extract_sections(all_text) if all_text else {}
        results.append({
            "mod": name,
            "folder": str(folder),
            "readmes": [str(p) for p in readmes],
            "sections": sections,
        })
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    # Summary
    with_sections = sum(1 for r in results if r["sections"])
    with_folder = sum(1 for r in results if r["folder"])
    print(f"Mods: {len(mods)} | With folder: {with_folder} | With extracted sections: {with_sections}")
    print(f"Output: {OUT_JSON}")


if __name__ == "__main__":
    main()
