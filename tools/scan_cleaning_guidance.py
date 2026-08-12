#!/usr/bin/env python3
"""Scan mod readmes for plugin cleaning guidance."""
from __future__ import annotations

import re
from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")
LOAD = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
)
OUT = Path(__file__).resolve().parents[1] / "bs files" / "CLEANING_GUIDANCE_SCAN.txt"

SKIP_DIRS = {"meshes", "textures", "icons", "bookart", "sound", "music", "fonts", "screens", "mwse"}

STRONG = re.compile(
    r"do\s+not\s+clean|don'?t\s+clean|never\s+clean|should\s+not\s+(?:be\s+)?clean|"
    r"not\s+clean\s+these|testool\s+will\s+break|"
    r"doesn'?t\s+need\s+it.*clean|does\s+not\s+need.*clean|"
    r"no\s+need\s+to\s+clean|do\s+not\s+use\s+testool.*clean|"
    r"pre-?cleaned|already\s+cleaned\s+using",
    re.I,
)

ALREADY = re.compile(
    r"(?:has\s+been|was|mod\s+has\s+been|plugin\s+has\s+been|cleaned\s+with|"
    r"already\s+(?:been\s+)?cleaned)\s+(?:with\s+)?(?:tes3cmd|testool|tes3cdmd|"
    r"enchanted\s+editor|ee\b|morrowind\s+enchanted)",
    re.I,
)

RECOMMEND = re.compile(
    r"recommended\s+that\s+you\s+clean|should\s+clean|need\s+to\s+clean|must\s+clean|"
    r"clean\s+(?:it|this\s+mod|the\s+mod|your\s+plugins?)\s+with|"
    r"contains\s+(?:evil\s+)?gmsts|dirty\s+(?:ref|plugin|edit|gmst|reference|landscape)",
    re.I,
)

FALSE_POS = re.compile(
    r"clean\s+your\s+save|save\s+clean|mud\s+bath|clean\s+up|cleanup|"
    r"not\s+cleaned\s+up|dirty\s+muriel|stinkers|clean\s+a\s+save|"
    r"savegame|save\s+game",
    re.I,
)


def enabled_plugins() -> set[str]:
    return {
        line.strip().lower()
        for line in LOAD.read_text(encoding="utf-8", errors="replace").splitlines()
        if line.strip() and not line.startswith("#")
    }


def is_doc(path: Path) -> bool:
    if path.suffix.lower() not in {".txt", ".md", ".html", ".htm", ".rtf"}:
        return False
    if any(part.lower() in SKIP_DIRS for part in path.parts):
        return False
    name = path.name.lower()
    if any(x in name for x in ("readme", "read me", "read_me", "changelog", "install")):
        return True
    if path.suffix.lower() in {".txt", ".md", ".html"}:
        return True
    return False


def snippet(text: str, start: int, end: int, width: int = 240) -> str:
    s = max(0, start - 80)
    e = min(len(text), end + 120)
    return re.sub(r"\s+", " ", text[s:e]).strip()[:width]


def main() -> None:
    enabled = enabled_plugins()
    strong: list[tuple] = []
    already: list[tuple] = []
    recommend: list[tuple] = []

    for mod_dir in sorted(MODS.iterdir()):
        if not mod_dir.is_dir():
            continue
        plugins = {
            p.name.lower()
            for p in mod_dir.rglob("*")
            if p.suffix.lower() in {".esp", ".esm", ".esl"}
        }
        active = bool(plugins & enabled)

        for path in mod_dir.rglob("*"):
            if not is_doc(path):
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if len(text) > 600_000:
                continue

            for pat, bucket in ((STRONG, strong), (ALREADY, already), (RECOMMEND, recommend)):
                for m in pat.finditer(text):
                    sn = snippet(text, m.start(), m.end())
                    if FALSE_POS.search(sn):
                        continue
                    bucket.append((mod_dir.name, path.name, sn, active))
                    break
                else:
                    continue
                break

    clean_plugins = sorted(p for p in enabled if p.startswith("clean_"))

    lines = [
        "PLUGIN CLEANING GUIDANCE SCAN",
        "=" * 72,
        f"Mods root: {MODS}",
        f"Enabled plugins: {len(enabled)}",
        f"Clean_* plugins in load order: {len(clean_plugins)}",
        "",
        "SECTION 1: DO NOT CLEAN (explicit author warnings)",
        "-" * 72,
    ]
    seen: set[tuple[str, str]] = set()
    for mod, doc, sn, act in strong:
        key = (mod, doc)
        if key in seen:
            continue
        seen.add(key)
        tag = "ACTIVE" if act else "installed-only"
        lines += [f"[{tag}] {mod}", f"  doc: {doc}", f"  > {sn}", ""]

    lines += [
        "",
        "SECTION 2: ALREADY CLEANED (informational — re-cleaning usually unnecessary)",
        "-" * 72,
    ]
    seen.clear()
    for mod, doc, sn, act in already:
        if not act:
            continue
        key = (mod, doc)
        if key in seen:
            continue
        seen.add(key)
        lines += [f"[ACTIVE] {mod}", f"  doc: {doc}", f"  > {sn}", ""]

    lines += [
        "",
        "SECTION 3: Clean_* plugins currently in your load order",
        "-" * 72,
    ]
    for p in clean_plugins:
        lines.append(f"  {p}")

    lines += [
        "",
        "SECTION 4: Recommends cleaning (sample — mods that say they are dirty)",
        "-" * 72,
    ]
    seen.clear()
    count = 0
    for mod, doc, sn, act in recommend:
        if not act:
            continue
        key = mod
        if key in seen:
            continue
        seen.add(key)
        lines += [f"[ACTIVE] {mod}", f"  > {sn[:200]}", ""]
        count += 1
        if count >= 25:
            lines.append("  ... truncated (see full scan for more)")
            break

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"Strong warnings: {len({(m,d) for m,d,_,_ in strong})}")
    print(f"Already-cleaned active mods: {len({m for m,_,_,a in already if a})}")


if __name__ == "__main__":
    main()
