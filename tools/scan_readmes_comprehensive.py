#!/usr/bin/env python3
"""
Comprehensive readme scan: Nexus IDs, REQUIREMENTS, CONFLICTS, COMPATIBILITY,
NOTES, LOAD ORDER, PATCHES, VERSION. Output for full live-doc fill.
"""
from __future__ import annotations

import os
import re
import json
from pathlib import Path

KADO_MODLIST = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\modlist.txt")
MODS_DIR = Path(r"C:\Games\Morrowind mods\Mods")
DOWNLOADS_DIR = Path(r"C:\Games\Morrowind mods\downloads")
OUT_JSON = Path(r"c:\Games\Steam\steamapps\common\Morrowind\readme_extracts_comprehensive.json")

# Nexus ID patterns (order matters; first match wins per mod)
NEXUS_PATTERNS = [
    re.compile(r"nexusmods\.com/morrowind/mods/(\d+)", re.I),
    re.compile(r"nexusmods\.com/morrowind/mods/(\d+)\?tab=files", re.I),
    re.compile(r"\bNexus[:\s]+(\d{4,6})\b", re.I),
    re.compile(r"\(Nexus[:\s]*(\d{4,6})\)", re.I),
    re.compile(r"#(\d{4,6})\s*[)\]]", re.I),
    re.compile(r"mods?[/\s](\d{4,6})\b", re.I),
]

# Section headers: line-based extraction
SECTION_HEADERS = [
    "COMPATIBILITY", "COMPATIBILTIY", "REQUIREMENTS", "REQUIRES", "REQUIRED",
    "CONFLICTS", "CONFLICT", "INCOMPATIB", "INCOMPATIBLE",
    "NOTES", "NOTE", "LOAD ORDER", "INSTALL ORDER", "INSTALLATION ORDER",
    "DESCRIPTION", "INSTALLATION", "INSTALL ",
    "PATCHES", "PATCH ", "RECOMMENDED", "VERSION", "CHANGELOG",
]
SECTION_HEADERS_RE = "|".join(re.escape(h) for h in SECTION_HEADERS)
HEADER_LINE = re.compile(rf"^(?:[\d.]+\s+)?(\b(?:{SECTION_HEADERS_RE})\b\s*:?\s*)$", re.I)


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
    candidates = []
    if not mods_dir.is_dir():
        return None
    for c in mods_dir.iterdir():
        if not c.is_dir() or "_separator" in c.name:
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
    def key(p: Path):
        return (1 if ("Docs" in str(p) or "docs" in str(p)) else 0)
    found.sort(key=key)
    return found[:8]


def extract_nexus_ids(text: str) -> list[str]:
    seen = set()
    out = []
    for pat in NEXUS_PATTERNS:
        for m in pat.finditer(text):
            n = m.group(1)
            if n not in seen and 1000 <= int(n) <= 999999:
                seen.add(n)
                out.append(n)
    return out


def normalize_section_key(label: str) -> str:
    label = re.sub(r"\s+", " ", label).strip().upper().rstrip(":")
    if "COMPATIBILTI" in label or "COMPATIBILITY" in label:
        return "COMPATIBILITY"
    if "REQUIR" in label:
        return "REQUIREMENTS"
    if "CONFLICT" in label or "INCOMPATIB" in label:
        return "CONFLICTS"
    if label == "NOTES" or (label == "NOTE") or (label.startswith("NOTE") and "LOAD" not in label and len(label) < 10):
        return "NOTES"
    if "LOAD ORDER" in label or "INSTALL" in label:
        return "LOAD ORDER"
    if "PATCH" in label or "RECOMMENDED" in label:
        return "PATCHES"
    if "VERSION" in label:
        return "VERSION"
    if "CHANGELOG" in label:
        return "CHANGELOG"
    if "DESCRIPTION" in label:
        return "DESCRIPTION"
    if "INSTALL" in label:
        return "INSTALLATION"
    return "NOTES"


def extract_sections(text: str) -> dict[str, str]:
    out = {}
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        m = HEADER_LINE.match(lines[i].strip())
        if m:
            label = m.group(1).strip()
            key = normalize_section_key(label)
            buf = []
            i += 1
            while i < len(lines):
                line = lines[i]
                if HEADER_LINE.match(line.strip()) or (line.strip().startswith("=====") or line.strip().startswith("-----")):
                    break
                buf.append(line)
                i += 1
            content = "\n".join(buf).strip()
            content = re.sub(r"\n{3,}", "\n\n", content)
            if len(content) >= 15:
                if key == "CHANGELOG":
                    content = content[:2000]
                else:
                    content = content[:5000]
                if key not in out or len(content) > len(out.get(key, "")):
                    out[key] = content
            continue
        i += 1
    return out


def main():
    mods = parse_modlist(KADO_MODLIST)
    results = []
    for name in mods:
        folder = find_mod_folder(name, MODS_DIR)
        if not folder:
            results.append({
                "mod": name, "folder": None, "readmes": [], "sections": {},
                "nexus_ids": [], "nexus_id": None,
            })
            continue
        readmes = find_readmes(folder)
        all_text = ""
        for r in readmes:
            try:
                all_text += r.read_text(encoding="utf-8", errors="replace") + "\n\n"
            except Exception:
                pass
        nexus_ids = extract_nexus_ids(all_text) if all_text else []
        nexus_id = nexus_ids[0] if nexus_ids else None
        sections = extract_sections(all_text) if all_text else {}
        results.append({
            "mod": name,
            "folder": str(folder),
            "readmes": [str(p) for p in readmes],
            "sections": sections,
            "nexus_ids": nexus_ids,
            "nexus_id": nexus_id,
        })
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    with_sections = sum(1 for r in results if r["sections"])
    with_nexus = sum(1 for r in results if r["nexus_id"])
    print(f"Mods: {len(mods)} | With sections: {with_sections} | With Nexus ID: {with_nexus}")
    print(f"Output: {OUT_JSON}")


if __name__ == "__main__":
    main()
