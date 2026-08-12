#!/usr/bin/env python3
"""Final load-order sweep: one plugin at a time with neighbor cross-check.

For each plugin (top -> bottom):
  - readme (LOAD ORDER / COMPATIBILITY / CONFLICTS / REQUIREMENTS)
  - analysis docs keyword hits (bs files, load_order_tweaked_compact, master refs)
  - mlox ORDER rules involving this plugin vs neighbors + all installed pairs
  - cross-check plugin above and below (even if just reviewed)

Output:
  bs files/FINAL_LOADORDER_SWEEP_2026_07_03.txt  (full trace)
  bs files/FINAL_LOADORDER_SWEEP_ISSUES_2026_07_03.txt  (WARN/FAIL only)
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import datetime
from pathlib import Path

LOADORDER = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt")
MODS_DIR = Path(r"C:\Games\Morrowind mods\Mods")
MLOX_BASE = Path(r"c:\Games\Steam\steamapps\common\Morrowind\mlox\mlox_base.txt")
MLOX_USER = Path(r"C:\Games\Morrowind mods\mlox_user.txt")
MLOX_USER_SUG = Path(r"c:\Games\Steam\steamapps\common\Morrowind\mlox_user_suggested.txt")
ANALYSIS_ROOT = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
OUT_FULL = ANALYSIS_ROOT / "bs files" / "FINAL_LOADORDER_SWEEP_2026_07_03.txt"
OUT_ISSUES = ANALYSIS_ROOT / "bs files" / "FINAL_LOADORDER_SWEEP_ISSUES_2026_07_03.txt"

SECTION_HEADERS = (
    "COMPATIBILITY", "REQUIREMENTS", "REQUIRES", "CONFLICTS", "CONFLICT",
    "LOAD ORDER", "INSTALL ORDER", "INSTALLATION ORDER", "NOTES",
)
HEADER_RE = re.compile(
    r"^(\s*(?:"
    + "|".join(re.escape(h) for h in SECTION_HEADERS)
    + r")\s*:?\s*)$",
    re.I | re.M,
)
LO_HINT_RE = re.compile(
    r"(load\s+(?:order|after|before|below|above|under|over)|"
    r"must\s+(?:load|be)\s+(?:after|before|below|above)|"
    r"(?:place|put|position)\s+(?:after|before|below|above)|"
    r"order\s*:\s*.+\.esp)",
    re.I,
)
ESP_MENTION_RE = re.compile(r"[\w\s'\-\(\)]+\.(?:esp|esm)", re.I)
ORDER_BEFORE_RE = re.compile(
    r"(?:load|place|put|position|must\s+be|should\s+be|needs\s+to\s+be)\s+"
    r"(?:after|below|under|later\s+than)\s+(.{3,80}?)(?:\.|,|\n|$)",
    re.I,
)
ORDER_AFTER_RE = re.compile(
    r"(?:load|place|put|position|must\s+be|should\s+be|needs\s+to\s+be)\s+"
    r"(?:before|above|over|earlier\s+than)\s+(.{3,80}?)(?:\.|,|\n|$)",
    re.I,
)


def load_plugins(path: Path) -> list[str]:
    return [
        l.strip()
        for l in path.read_text(encoding="utf-8", errors="replace").splitlines()
        if l.strip() and not l.startswith("#")
    ]


def build_esp_index(mods_dir: Path) -> dict[str, Path]:
    """Map esp/esm lowercase -> mod folder (first wins if duplicate)."""
    idx: dict[str, Path] = {}
    if not mods_dir.is_dir():
        return idx
    for mod in mods_dir.iterdir():
        if not mod.is_dir() or "_separator" in mod.name:
            continue
        for root, _, files in os.walk(mod):
            for f in files:
                if f.lower().endswith((".esp", ".esm")):
                    key = f.lower()
                    if key not in idx:
                        idx[key] = mod
    return idx


def find_readmes(folder: Path) -> list[Path]:
    found: list[Path] = []
    for root, _, files in os.walk(folder):
        for f in files:
            low = f.lower()
            if "readme" in low or (low.endswith((".txt", ".md")) and "readme" in root.lower()):
                p = Path(root) / f
                if "changelog" not in low:
                    found.append(p)
    found.sort(key=lambda p: (0 if "docs" in str(p).lower() else 1, len(str(p))))
    return found[:6]


def extract_sections(text: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    matches = list(HEADER_RE.finditer(text))
    for i, m in enumerate(matches):
        label = re.sub(r"\s+", " ", m.group(1)).strip().upper().rstrip(":")
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        if len(body) >= 8:
            key = label
            if "COMPATIBIL" in key:
                key = "COMPATIBILITY"
            elif key.startswith("REQUIRE"):
                key = "REQUIREMENTS"
            elif "CONFLICT" in key:
                key = "CONFLICTS"
            elif "LOAD" in key or "INSTALL" in key:
                key = "LOAD ORDER"
            sections[key] = body[:2000]
    return sections


def load_analysis_corpus() -> list[tuple[str, str]]:
    paths: list[Path] = []
    for pat in (
        "bs files/*.txt",
        "bs files/archived_from_root/*.txt",
        "load_order_tweaked_compact.txt",
        "bs files/load_order_tweaked_mlox_notes.txt",
        "bs files/master_mod_reference.txt",
        "bs files/my_mod_overview.txt",
    ):
        paths.extend(ANALYSIS_ROOT.glob(pat))
    corpus: list[tuple[str, str]] = []
    seen: set[str] = set()
    for p in sorted(set(paths)):
        if not p.is_file():
            continue
        rel = str(p.relative_to(ANALYSIS_ROOT))
        if rel in seen:
            continue
        seen.add(rel)
        try:
            corpus.append((rel, p.read_text(encoding="utf-8", errors="replace")))
        except OSError:
            pass
    return corpus


def keywords_for_plugin(name: str) -> list[str]:
    stem = Path(name).stem
    kws = [stem, name]
    # token variants
    parts = re.split(r"[\s_\-]+", stem)
    if len(parts) >= 2:
        kws.append(" ".join(parts[:2]))
    if parts:
        kws.append(parts[0])
    # dedupe preserve order
    out: list[str] = []
    for k in kws:
        k = k.strip()
        if len(k) >= 4 and k.lower() not in {x.lower() for x in out}:
            out.append(k)
    return out


def search_analysis(corpus: list[tuple[str, str]], kws: list[str], limit: int = 4) -> list[str]:
    hits: list[str] = []
    for rel, text in corpus:
        low = text.lower()
        for kw in kws:
            if len(kw) < 4:
                continue
            pos = low.find(kw.lower())
            if pos == -1:
                continue
            snippet = text[max(0, pos - 40) : pos + 120].replace("\n", " ").strip()
            hits.append(f"{rel}: …{snippet}…")
            break
        if len(hits) >= limit:
            break
    return hits


def parse_mlox_orders() -> list[tuple[str, str]]:
    orders: list[tuple[str, str]] = []
    for path in (MLOX_BASE, MLOX_USER, MLOX_USER_SUG):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        i = 0
        while i < len(lines):
            if re.match(r"^\s*\[Order\]\s*$", lines[i], re.I):
                block: list[str] = []
                i += 1
                while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith("["):
                    block.append(lines[i].strip().strip('"'))
                    i += 1
                for j in range(len(block) - 1):
                    orders.append((block[j], block[j + 1]))
                continue
            for m in re.finditer(r'ORDER\s+"([^"]+)"\s+"([^"]+)"', lines[i], re.I):
                orders.append((m.group(1), m.group(2)))
            i += 1
    return orders


def fnmatch_plugin(pattern: str, plugin: str) -> bool:
    pat = pattern.strip().strip('"').lower()
    pl = plugin.lower()
    if pat == pl:
        return True
    regex = re.escape(pat).replace(r"\*", ".*")
    return re.match(f"^{regex}$", pl, re.I) is not None


def resolve_pattern(pattern: str, plugins: list[str]) -> str | None:
    for p in plugins:
        if fnmatch_plugin(pattern, p):
            return p
    return None


def build_mlox_index(
    plugins: list[str],
    orders: list[tuple[str, str]],
) -> dict[str, list[tuple[str, str, str, str]]]:
    """Map plugin lower -> list of (before, after, before_pat, after_pat) violations if wrong."""
    idx = {p.lower(): i for i, p in enumerate(plugins)}
    resolved: list[tuple[str, str, str, str]] = []
    for a_pat, b_pat in orders:
        a = resolve_pattern(a_pat, plugins)
        b = resolve_pattern(b_pat, plugins)
        if a and b:
            resolved.append((a, b, a_pat, b_pat))
    by_plugin: dict[str, list[tuple[str, str, str, str]]] = {}
    for a, b, ap, bp in resolved:
        if idx[a.lower()] >= idx[b.lower()]:
            entry = (a, b, ap, bp)
            by_plugin.setdefault(a.lower(), []).append(entry)
            by_plugin.setdefault(b.lower(), []).append(entry)
    return by_plugin


def mlox_violations_for(
    plugin: str,
    mlox_by_plugin: dict[str, list[tuple[str, str, str, str]]],
    idx: dict[str, int],
) -> list[str]:
    out: list[str] = []
    for a, b, ap, bp in mlox_by_plugin.get(plugin.lower(), []):
        out.append(
            f"mlox: '{a}' should be BEFORE '{b}' (#{idx[a.lower()]+1} vs #{idx[b.lower()]+1})"
        )
    return out


def neighbor_order_hints(
    sections: dict[str, str],
    neighbor: str,
    direction: str,
) -> list[str]:
    """Return hints that contradict current neighbor placement."""
    hints: list[str] = []
    combined = "\n".join(sections.get(k, "") for k in ("LOAD ORDER", "COMPATIBILITY", "CONFLICTS", "NOTES"))
    if not combined:
        return hints
    n_stem = Path(neighbor).stem.lower()
    n_low = neighbor.lower()
    if n_stem not in combined.lower() and n_low not in combined.lower():
        return hints
    for m in ORDER_BEFORE_RE.finditer(combined):
        target = m.group(1).strip().lower()
        if n_stem in target or n_low in target:
            if direction == "above":
                hints.append(f"readme says load AFTER '{neighbor}' but it is ABOVE")
    for m in ORDER_AFTER_RE.finditer(combined):
        target = m.group(1).strip().lower()
        if n_stem in target or n_low in target:
            if direction == "below":
                hints.append(f"readme says load BEFORE '{neighbor}' but it is BELOW")
    return hints


def lo_snippets(sections: dict[str, str]) -> list[str]:
    snippets: list[str] = []
    for key in ("LOAD ORDER", "COMPATIBILITY", "CONFLICTS", "REQUIREMENTS"):
        body = sections.get(key, "")
        if not body:
            continue
        for line in body.splitlines():
            if LO_HINT_RE.search(line) or ".esp" in line.lower() or ".esm" in line.lower():
                s = line.strip()
                if s and len(s) > 10:
                    snippets.append(f"[{key}] {s[:160]}")
        if len(snippets) >= 5:
            break
    return snippets[:5]


def sweep_plugin(
    i: int,
    plugins: list[str],
    esp_mod: dict[str, Path],
    readme_cache: dict[str, dict[str, str]],
    corpus: list[tuple[str, str]],
    idx: dict[str, int],
    mlox_by_plugin: dict[str, list[tuple[str, str, str, str]]],
    pair_mlox: dict[frozenset[str], tuple[str, str]],
) -> tuple[str, list[str]]:
    """Return (status, issue_lines)."""
    name = plugins[i]
    pos = i + 1
    above = plugins[i - 1] if i > 0 else None
    below = plugins[i + 1] if i + 1 < len(plugins) else None
    issues: list[str] = []
    notes: list[str] = []

    mod = esp_mod.get(name.lower())
    sections = readme_cache.get(name.lower(), {})
    if mod:
        notes.append(f"mod: {mod.name}")
    else:
        issues.append("no mod folder found for esp")
    if sections:
        notes.extend(lo_snippets(sections))
    else:
        notes.append("readme: (none / no LO sections)")

    kws = keywords_for_plugin(name)
    ahits = search_analysis(corpus, kws)
    if ahits:
        notes.extend(f"analysis: {h}" for h in ahits)

    mv = mlox_violations_for(name, mlox_by_plugin, idx)
    issues.extend(mv)

    # Cross-check neighbors
    for neighbor, direction in ((above, "above"), (below, "below")):
        if not neighbor:
            continue
        npos = idx[neighbor.lower()] + 1
        notes.append(f"neighbor {direction}: #{npos} {neighbor}")
        issues.extend(neighbor_order_hints(sections, neighbor, direction))
        nsec = readme_cache.get(neighbor.lower(), {})
        rev_dir = "below" if direction == "above" else "above"
        for hint in neighbor_order_hints(nsec, name, rev_dir):
            issues.append(f"neighbor {neighbor}: {hint}")

        pair_key = frozenset({name.lower(), neighbor.lower()})
        if pair_key in pair_mlox:
            a, b = pair_mlox[pair_key]
            if idx[a.lower()] >= idx[b.lower()]:
                issues.append(f"pair mlox: '{a}' should be BEFORE '{b}' (neighbor check)")

    status = "FAIL" if any("mlox" in x or "AFTER" in x or "BEFORE" in x for x in issues) else (
        "WARN" if issues else "OK"
    )
    if not issues and not sections and not ahits and not mod:
        status = "WARN"

    block = [
        f"{'='*72}",
        f"#{pos} {name}  [{status}]",
    ]
    if above:
        block.append(f"  above: #{idx[above.lower()]} {above}")
    if below:
        block.append(f"  below: #{idx[below.lower()]} {below}")
    block.extend(f"  {n}" for n in notes)
    if issues:
        block.append("  ISSUES:")
        block.extend(f"    ! {x}" for x in issues)
    return status, block


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=1, help="1-based plugin index to start")
    parser.add_argument("--end", type=int, default=0, help="1-based end (0 = all)")
    parser.add_argument("--issues-only", action="store_true")
    args = parser.parse_args()

    plugins = load_plugins(LOADORDER)
    idx = {p.lower(): i for i, p in enumerate(plugins)}
    print(f"Building esp index from {MODS_DIR}…", file=sys.stderr)
    esp_mod = build_esp_index(MODS_DIR)
    print(f"  {len(esp_mod)} esps indexed", file=sys.stderr)

    readme_cache: dict[str, dict[str, str]] = {}
    for i, p in enumerate(plugins):
        mod = esp_mod.get(p.lower())
        if not mod:
            continue
        if p.lower() in readme_cache:
            continue
        for rp in find_readmes(mod):
            try:
                text = rp.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            sec = extract_sections(text)
            if sec:
                readme_cache[p.lower()] = sec
                break

    print("Loading analysis corpus…", file=sys.stderr)
    corpus = load_analysis_corpus()
    print(f"  {len(corpus)} docs", file=sys.stderr)

    orders = parse_mlox_orders()
    print(f"  {len(orders)} mlox ORDER pairs", file=sys.stderr)
    mlox_by_plugin = build_mlox_index(plugins, orders)
    pair_mlox: dict[frozenset[str], tuple[str, str]] = {}
    idx_lo = {p.lower(): i for i, p in enumerate(plugins)}
    for a_pat, b_pat in orders:
        a = resolve_pattern(a_pat, plugins)
        b = resolve_pattern(b_pat, plugins)
        if a and b:
            pair_mlox[frozenset({a.lower(), b.lower()})] = (a, b)

    start = max(0, args.start - 1)
    end = len(plugins) if args.end <= 0 else min(len(plugins), args.end)

    full_lines: list[str] = [
        f"FINAL LOAD ORDER SWEEP — {datetime.now():%Y-%m-%d %H:%M}",
        f"Profile: Kado | plugins: {len(plugins)} | range: #{start+1}-#{end}",
        "Method: per-plugin readme + analysis + mlox + neighbor cross-check",
        "",
    ]
    issue_summary: list[str] = []
    counts = {"OK": 0, "WARN": 0, "FAIL": 0}

    for i in range(start, end):
        status, block = sweep_plugin(
            i, plugins, esp_mod, readme_cache, corpus, idx, mlox_by_plugin, pair_mlox
        )
        counts[status] += 1
        if not args.issues_only or status != "OK":
            full_lines.extend(block)
            full_lines.append("")
        if status != "OK":
            issue_summary.append(f"#{i+1} {plugins[i]} [{status}]")
            issue_summary.extend(f"  ! {ln}" for ln in block if ln.startswith("    !"))

    summary = [
        "",
        "=" * 72,
        "SUMMARY",
        f"  OK:   {counts['OK']}",
        f"  WARN: {counts['WARN']}",
        f"  FAIL: {counts['FAIL']}",
        f"  Readmes with LO sections: {len(readme_cache)}",
    ]
    full_lines = full_lines[:4] + summary + [""] + full_lines[4:]
    OUT_FULL.write_text("\n".join(full_lines) + "\n", encoding="utf-8")

    issue_doc = [
        f"FINAL SWEEP ISSUES — {datetime.now():%Y-%m-%d %H:%M}",
        f"FAIL: {counts['FAIL']}  WARN: {counts['WARN']}  (of {end-start} scanned)",
        "",
        *issue_summary,
    ]
    OUT_ISSUES.write_text("\n".join(issue_doc) + "\n", encoding="utf-8")

    print(f"Wrote {OUT_FULL}")
    print(f"Wrote {OUT_ISSUES}")
    print(f"OK={counts['OK']} WARN={counts['WARN']} FAIL={counts['FAIL']}")
    return 0 if counts["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
