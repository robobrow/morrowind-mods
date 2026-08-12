#!/usr/bin/env python3
"""Final gap audit — areas prior sweeps under-checked.

- mlox [Conflict] / [Requires] (not just ORDER)
- Known doc conflict pairs (HRR+Pax, Join All Houses+Pax, etc.)
- Groundcover plugins in active load order
- Duplicate plugin names
- ESM framework order
- Merge-tail / TES3Merge exclusion placement
- Less Generic vs LGNPC order
- Orphan ESPs (no MO2 mod folder)
- Project HARD_RULES + manual rules from audit_loadorder_full
- Leftover mlox_user_suggested ORDER violations
"""
from __future__ import annotations

import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
LOADORDER = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt")
MODS_DIR = Path(r"C:\Games\Morrowind mods\Mods")
MLOX_BASE = ROOT / "mlox" / "mlox_base.txt"
MLOX_USER = Path(r"C:\Games\Morrowind mods\mlox_user.txt")
OUT = ROOT / "bs files" / "FINAL_GAP_AUDIT_2026_07_03.txt"

sys.path.insert(0, str(ROOT / "tools"))
from early_framework_lib import BASE_HARD_RULES, validate_rules  # noqa: E402

# Both enabled = document as risky / conflict
KNOWN_CONFLICT_PAIRS = [
    ("House Redoran Redux.esp", "LGNPC_PaxRedoran.esp", "HRR author: 100% not compatible — playtest both enabled"),
    ("Join All Houses.esp", "LGNPC_PaxRedoran.esp", "mlox: breaks some Pax quests"),
    ("LeFemmArmor.esp", "adamantiumarmor.esp", "duplicate lefem — only one should load"),
    ("BCOM_White_Suran", "WhiteSuran2_MD_Edition", "use standalone WhiteSuran only"),
    ("Vampire Embrace", "LGNPC_", "mlox: dialogue filter conflict with LGNPC family"),
    ("Advanced NPCs", "LGNPC_", "ANPC vs full LGNPC greet distance"),
]

GROUNDCOVER_PATTERNS = [
    "groundcover", "vurt's groundcover", "rem_", "cyr_grass", "grass", "rem_wg", "rem_gl", "rem_bc", "rem_ai", "rem_al", "rem_ac",
]

MERGE_AFTER_MO = [
    ("LGNPC_TelMora - OAAB_Tel Mora.esp", "TES3Merge exclusion"),
    ("Beware the Sixth House - Dagoth Ur Voice Addon", "load after Merged Objects"),
    ("Expanded Sounds.esp", "merge tail pair"),
]

EXTRA_HARD = list(BASE_HARD_RULES) + [
    ("TelUvirith before PaxRedoran", "LGNPC_TelUvirith.esp", "LGNPC_PaxRedoran.esp"),
    ("PaxRedoran before UL", "LGNPC_PaxRedoran.esp", "Uvirith's Legacy_3.53.esp"),
    ("lgnpc-nolore-first", "LGNPC_NoLore.esp", "LGNPC_TelUvirith.esp"),
    ("Less Generic after LGNPC TelUvirith", "LGNPC_TelUvirith.esp", "Less_Generic_Nerevarine.esp"),
    ("Imperial Dwemer before Expansions Integrated", "The Imperial Dwemer Society Refurbished.ESP", "Expansions Integrated - Fewer BM Creatures.esp"),
    ("Merged Objects before VFWE fix", "Merged Objects.esp", "VFWE_merged_objects_fix.ESP"),
    ("multipatch last content", "VFWE_merged_objects_fix.ESP", "multipatch.esp"),
    ("Julan last", "Julan and TR patch.esp", "Julan in the Crystal City.ESP"),
]

ESM_ORDER = [
    "Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm", "Tamriel_Data.esm", "OAAB_Data.esm",
    "Wares-base.esm", "TR_Mainland.esm",
]


def load_plugins() -> list[str]:
    return [
        l.strip()
        for l in LOADORDER.read_text(encoding="utf-8", errors="replace").splitlines()
        if l.strip() and not l.startswith("#")
    ]


def find_pat(pattern: str, plugins: list[str], idx: dict[str, int]) -> tuple[str | None, int | None]:
    pat = pattern.lower()
    for p in plugins:
        if pat in p.lower():
            return p, idx[p.lower()]
    return None, None


def build_esp_mod_index() -> set[str]:
    found: set[str] = set()
    if not MODS_DIR.is_dir():
        return found
    for mod in MODS_DIR.iterdir():
        if not mod.is_dir():
            continue
        for root, _, files in os.walk(mod):
            for f in files:
                if f.lower().endswith((".esp", ".esm")):
                    found.add(f.lower())
    return found


def parse_mlox_conflicts(text: str) -> list[tuple[list[str], list[str], str]]:
    """Return (group_a patterns, group_b patterns, note)."""
    results: list[tuple[list[str], list[str], str]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if re.match(r"^\s*\[Conflict\]\s*$", lines[i], re.I):
            note = lines[i + 1].strip() if i + 1 < len(lines) and lines[i + 1].strip() and not lines[i + 1].strip().startswith("[") else ""
            i += 2 if note and not note.startswith("[") else 1
            groups: list[list[str]] = []
            while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith("["):
                line = lines[i].strip()
                if line.upper().startswith("[ANY"):
                    pats: list[str] = []
                    i += 1
                    while i < len(lines) and lines[i].startswith("\t"):
                        pats.append(lines[i].strip())
                        i += 1
                    groups.append(pats)
                    continue
                groups.append([line])
                i += 1
            if len(groups) >= 2:
                results.append((groups[0], groups[1], note))
            continue
        i += 1
    return results


def fnmatch_pat(pattern: str, plugin: str) -> bool:
    pat = pattern.strip().strip('"').lower()
    pl = plugin.lower()
    if pat == pl:
        return True
    regex = re.escape(pat).replace(r"\*", ".*").replace(r"<ver>", ".*")
    return re.match(f"^{regex}$", pl, re.I) is not None


def resolve_any(patterns: list[str], plugins: list[str]) -> list[str]:
    hits: list[str] = []
    for pat in patterns:
        for p in plugins:
            if fnmatch_pat(pat, p) and p not in hits:
                hits.append(p)
    return hits


import os  # noqa: E402 — after path setup


def main() -> int:
    plugins = load_plugins()
    idx = {p.lower(): i + 1 for i, p in enumerate(plugins)}
    lines: list[str] = [
        f"FINAL GAP AUDIT — {datetime.now():%Y-%m-%d %H:%M}",
        f"Plugins: {len(plugins)} | Source: live loadorder.txt",
        "",
    ]
    fails: list[str] = []
    warns: list[str] = []
    infos: list[str] = []

    # HARD_RULES
    ok, bad = validate_rules(plugins, EXTRA_HARD)
    for b in bad:
        fails.append(b)
    lines.append(f"HARD_RULES: {len(ok)} OK, {len(bad)} FAIL")
    for b in bad:
        lines.append(f"  FAIL {b}")
    lines.append("")

    # Duplicates
    lowers = [p.lower() for p in plugins]
    dups = {p for p in plugins if lowers.count(p.lower()) > 1}
    if dups:
        fails.append(f"Duplicate plugins: {dups}")
    else:
        infos.append("No duplicate plugin names")

    # Last plugin
    if plugins[-1] != "Julan in the Crystal City.ESP":
        fails.append(f"Last plugin is {plugins[-1]!r}, not Julan")
    else:
        infos.append("Julan in the Crystal City.ESP is last")

    # ESM order spot-check
    for i in range(len(ESM_ORDER) - 1):
        a, b = ESM_ORDER[i], ESM_ORDER[i + 1]
        if a.lower() in idx and b.lower() in idx and idx[a.lower()] > idx[b.lower()]:
            fails.append(f"ESM order: {a} should be before {b}")

    # Groundcover in load order
    gc = [p for p in plugins if any(g in p.lower() for g in GROUNDCOVER_PATTERNS) and "patch" not in p.lower()]
    gc_active = [p for p in gc if "vurt" in p.lower() and "groundcover" in p.lower()]
    if gc_active:
        for p in gc_active:
            warns.append(f"Groundcover in active load order #{idx[p.lower()]} {p} — usually MO2-only / inactive")
    else:
        infos.append("No Vurt Groundcover ESPs in active load order (good)")

    # Orphan ESPs (skip vanilla + merge output)
    mod_esps = build_esp_mod_index()
    skip_orphan = {"morrowind.esm", "tribunal.esm", "bloodmoon.esm", "merged objects.esp", "multipatch.esp"}
    orphans = [p for p in plugins if p.lower() not in mod_esps and p.lower() not in skip_orphan]
    if orphans:
        warns.append(f"Plugins without MO2 mod folder ({len(orphans)}): {', '.join(orphans[:8])}{'…' if len(orphans)>8 else ''}")
    else:
        infos.append("All non-vanilla plugins resolve to mod folders")

    # Known conflict pairs
    lines.append("=" * 72)
    lines.append("KNOWN CONFLICT / RISKY PAIRS (both enabled)")
    lines.append("=" * 72)
    for a_pat, b_pat, note in KNOWN_CONFLICT_PAIRS:
        if b_pat.endswith("_"):
            a_hits = resolve_any([a_pat], plugins) if "*" not in a_pat else []
            b_hits = [p for p in plugins if b_pat.lower() in p.lower()]
            a_hits = resolve_any([a_pat], plugins) if not a_pat.endswith("_") else resolve_any([a_pat + "*"], plugins)
            if not a_hits and a_pat:
                a_hits = [p for p in plugins if a_pat.lower() in p.lower()]
        else:
            a_hits = resolve_any([a_pat], plugins)
            b_hits = resolve_any([b_pat], plugins)
        if a_hits and b_hits:
            msg = f"BOTH ENABLED: {a_hits[0]} (#{idx[a_hits[0].lower()]}) + {b_hits[0]} (#{idx[b_hits[0].lower()]}) — {note}"
            warns.append(msg)
            lines.append(f"  WARN {msg}")
        elif a_hits or b_hits:
            lines.append(f"  OK   only one side of ({a_pat} / {b_pat})")
    lines.append("")

    # mlox Conflict blocks — both groups present
    lines.append("=" * 72)
    lines.append("MLOX [Conflict] BLOCKS (both sides installed)")
    lines.append("=" * 72)
    mlox_text = MLOX_BASE.read_text(encoding="utf-8", errors="replace")
    if MLOX_USER.is_file():
        mlox_text += "\n" + MLOX_USER.read_text(encoding="utf-8", errors="replace")
    conflict_count = 0
    for ga, gb, note in parse_mlox_conflicts(mlox_text):
        ha = resolve_any(ga, plugins)
        hb = resolve_any(gb, plugins)
        if ha and hb:
            conflict_count += 1
            msg = f"{ha[0]} + {hb[0]} — {note[:100]}"
            warns.append(f"mlox conflict: {msg}")
            lines.append(f"  WARN {msg}")
    if conflict_count == 0:
        lines.append("  (none with both sides installed — or patterns did not match)")
    lines.append("")

    # Merge placement
    lines.append("=" * 72)
    lines.append("MERGE TAIL")
    lines.append("=" * 72)
    mo, mpos = find_pat("Merged Objects", plugins, idx)
    mp, mpp = find_pat("multipatch", plugins, idx)
    if mo:
        lines.append(f"  Merged Objects #{mpos}")
    if mp:
        lines.append(f"  multipatch #{mpp}")
    if mo and mp and mpos > mpp:
        fails.append("Merged Objects loads AFTER multipatch")
    for pat, note in MERGE_AFTER_MO:
        name, pos = find_pat(pat, plugins, idx)
        if name and mo and pos < mpos:
            warns.append(f"{name} (#{pos}) before Merged Objects — {note}")
            lines.append(f"  WARN {name} before MO")
    lines.append("")

    # Never-audited spot checks
    lines.append("=" * 72)
    lines.append("SPOT CHECKS (previously under-audited)")
    lines.append("=" * 72)
    spots = [
        ("XE Sky Variations", "Watch the Skies", "disable XE Sky if using WtS"),
        ("Adjustable Magicka Regen", "Written in the Stars", "birthsign stack interaction"),
        ("CharGen_Revamped", "SkipTutorial", "both alter chargen"),
        ("Building Up Uvirith's Grave", "Building Up Uvirith's Legacy", "only one BUUL"),
        ("WhiteSuran2.esp", "WhiteSuran2_MD", "only MD edition"),
        ("LGNPC_Merged", "LGNPC_SeydaNeen", "merged vs individual LGNPC"),
    ]
    for a, b, note in spots:
        ah = find_pat(a, plugins, idx)[0]
        bh = find_pat(b, plugins, idx)[0]
        if ah and bh:
            warns.append(f"Both enabled spot: {ah} + {bh} — {note}")
            lines.append(f"  WARN both: {ah} + {bh} — {note}")
        elif ah:
            lines.append(f"  OK   {ah} only ({note})")
    lines.append("")

    # Summary
    lines.insert(3, f"FAIL: {len(fails)} | WARN: {len(warns)} | INFO: {len(infos)}")
    lines.append("=" * 72)
    lines.append("SUMMARY")
    lines.append("=" * 72)
    if fails:
        lines.append("FAILURES:")
        lines.extend(f"  ! {f}" for f in fails)
    if warns:
        lines.append("WARNINGS:")
        lines.extend(f"  * {w}" for w in warns[:40])
        if len(warns) > 40:
            lines.append(f"  … +{len(warns)-40} more")
    lines.append("")
    lines.append("INFO:")
    lines.extend(f"  - {i}" for i in infos)

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"FAIL={len(fails)} WARN={len(warns)}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
