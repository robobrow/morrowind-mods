#!/usr/bin/env python3
"""Scan mod readmes for TES3Merge / Merged Objects guidance.

Usage:
    python tools/scan_readme_merge_guidance.py
    python tools/scan_readme_merge_guidance.py --mods "C:\\Games\\Morrowind mods\\Mods"

Writes: bs files/MERGE_README_SCAN_LATEST.txt
"""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODS = Path(r"C:\Games\Morrowind mods\Mods")
DEFAULT_LOADORDER = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
)
OUT = ROOT / "bs files" / "MERGE_README_SCAN_LATEST.txt"

README_NAMES = re.compile(
    r"(readme|read.?me|changelog|install|notes|\.md$|\.txt$)",
    re.I,
)
SKIP_DIRS = {
    "meshes",
    "textures",
    "icons",
    "bookart",
    "sound",
    "music",
    "fonts",
    "screens",
}

# Priority patterns (first match wins category)
PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "DO_NOT_MERGE_OBJECTS",
        re.compile(
            r"(do\s+not|don't|dont|never|avoid|exclude|should\s+not|"
            r"if\s+in\s+doubt.*don'?t|do\s+not\s+include).{0,80}"
            r"(merge|merged\s+objects|tes3merge|object\s+merg)",
            re.I | re.S,
        ),
    ),
    (
        "DO_NOT_MERGE_DIALOGUES",
        re.compile(
            r"(do\s+not|don't|never).{0,60}(merged\s+dialog|dialogue\s+merg|testool.*dialog)",
            re.I | re.S,
        ),
    ),
    (
        "LOAD_AFTER_MERGED_OBJECTS",
        re.compile(
            r"(load|place|put).{0,40}(after|below|following).{0,40}"
            r"(merged\s+objects|tes3merge|merge\s+patch)",
            re.I | re.S,
        ),
    ),
    (
        "MERGE_REQUIRED",
        re.compile(
            r"(must|need|require|absolutely|strongly|be\s+sure\s+to|"
            r"you\s+will\s+need|advisable).{0,80}"
            r"(tes3merge|merge\s+(your\s+)?(level|object|leveled|record)|"
            r"merged\s+objects|object\s+merg|level+ed\s+list)",
            re.I | re.S,
        ),
    ),
    (
        "MERGE_MENTION",
        re.compile(
            r"(tes3merge|merged\s+objects|merge\s+objects|merge\s+level|"
            r"multipatch|mashed\s+patch|testool|wrye\s+mash)",
            re.I,
        ),
    ),
]


def read_enabled_plugins(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    out: set[str] = set()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and not line.startswith("*"):
            out.add(line.lower())
    return out


def mod_has_enabled_plugin(mod_dir: Path, enabled: set[str]) -> bool:
    for esp in mod_dir.rglob("*"):
        if esp.suffix.lower() in {".esp", ".esm", ".esl"}:
            if esp.name.lower() in enabled:
                return True
    return False


def is_readme_candidate(path: Path) -> bool:
    if path.suffix.lower() not in {".txt", ".md", ".html", ".rtf"}:
        return False
    name = path.name.lower()
    if any(part.lower() in SKIP_DIRS for part in path.parts):
        return False
    if README_NAMES.search(name):
        return True
    if "doc" in path.parts[-2].lower() if len(path.parts) >= 2 else False:
        return True
    return False


def snippet(text: str, match: re.Match[str], width: int = 220) -> str:
    start = max(0, match.start() - 60)
    end = min(len(text), match.end() + 60)
    s = re.sub(r"\s+", " ", text[start:end]).strip()
    if len(s) > width:
        s = s[: width - 3] + "..."
    return s


def scan_file(path: Path) -> list[tuple[str, str]]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    if len(text) > 500_000:
        text = text[:500_000]
    hits: list[tuple[str, str]] = []
    seen_cats: set[str] = set()
    for cat, pat in PATTERNS:
        m = pat.search(text)
        if m and cat not in seen_cats:
            hits.append((cat, snippet(text, m)))
            seen_cats.add(cat)
            if cat.startswith("DO_NOT"):
                break
    return hits


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mods", type=Path, default=DEFAULT_MODS)
    parser.add_argument("--loadorder", type=Path, default=DEFAULT_LOADORDER)
    args = parser.parse_args()

    enabled = read_enabled_plugins(args.loadorder)
    by_cat: dict[str, list[tuple[str, str, str, bool]]] = {
        c: [] for c, _ in PATTERNS
    }

    mods_dir = args.mods
    if not mods_dir.is_dir():
        raise SystemExit(f"Mods dir not found: {mods_dir}")

    for mod_dir in sorted(mods_dir.iterdir()):
        if not mod_dir.is_dir():
            continue
        active = mod_has_enabled_plugin(mod_dir, enabled)
        for doc in mod_dir.rglob("*"):
            if not doc.is_file() or not is_readme_candidate(doc):
                continue
            for cat, snip in scan_file(doc):
                rel = doc.relative_to(mod_dir)
                by_cat[cat].append((mod_dir.name, str(rel), snip, active))

    # dedupe by mod+category keeping first hit
    lines: list[str] = []
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines.append("MERGE GUIDANCE FROM MOD READMES")
    lines.append("=" * 80)
    lines.append(f"Scanned: {mods_dir}")
    lines.append(f"Load order: {args.loadorder} ({len(enabled)} enabled plugins)")
    lines.append(f"Generated: {stamp}")
    lines.append("")
    lines.append("Categories: DO_NOT_* = consider TES3Merge.ini FileFilters or post-merge tail")
    lines.append("            MERGE_REQUIRED = should be IN merge input (enabled during run)")
    lines.append("            LOAD_AFTER = keep after Merged Objects.esp in load order")
    lines.append("            [ACTIVE] = mod folder has an enabled plugin in load order")
    lines.append("")

    for cat, _ in PATTERNS:
        entries = by_cat[cat]
        if not entries:
            continue
        seen: set[tuple[str, str]] = set()
        lines.append("-" * 80)
        lines.append(cat)
        lines.append("-" * 80)
        for mod, rel, snip, active in sorted(entries, key=lambda x: (not x[3], x[0].lower())):
            key = (mod, snip[:80])
            if key in seen:
                continue
            seen.add(key)
            flag = "[ACTIVE]" if active else "[installed]"
            lines.append(f"{flag} {mod}")
            lines.append(f"  doc: {rel}")
            lines.append(f"  > {snip}")
            lines.append("")

    lines.append("-" * 80)
    lines.append("CURRENT TES3Merge.ini [FileFilters] (repo copy)")
    lines.append("-" * 80)
    ini = ROOT / "TES3Merge.ini"
    if ini.is_file():
        in_filters = False
        for line in ini.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip() == "[FileFilters]":
                in_filters = True
                continue
            if in_filters and line.startswith("["):
                break
            if in_filters and line.strip() and not line.strip().startswith(";"):
                lines.append(f"  {line.strip()}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {OUT} ({len(lines)} lines)")
    for cat, _ in PATTERNS:
        n = len({(m, s[:40]) for m, _, s, _ in by_cat[cat]})
        if n:
            print(f"  {cat}: {n} mods")


if __name__ == "__main__":
    main()
