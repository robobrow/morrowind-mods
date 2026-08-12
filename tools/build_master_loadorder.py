#!/usr/bin/env python3
"""Build master load order: mlox rules + live docs + bs-file manual constraints."""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
SOURCE = PROFILE / "loadorder.txt"
OUTPUT = PROFILE / "loadorder.txt.2026_07_03_02_21_47"
REPORT = ROOT / "bs files" / "LOADORDER_MASTER_REORDER_2026_07_03.txt"

MLOX_BASE = ROOT / "mlox_base.txt"
MLOX_USER_MODS = Path(r"C:\Games\Morrowind mods\mlox_user.txt")
MLOX_USER_SUG = ROOT / "mlox_user_suggested.txt"

# --- helpers from audit_loadorder_groups ---


def load_plugins(path: Path) -> list[str]:
    out: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def normalize_name(s: str) -> str:
    return s.strip().strip('"').strip("'")


def parse_mlox_order_blocks(text: str) -> list[tuple[str, str]]:
    orders: list[tuple[str, str]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if re.match(r"^\s*\[Order\]\s*;?", lines[i], re.I):
            block: list[str] = []
            i += 1
            while i < len(lines):
                s = lines[i].strip()
                if not s or s.startswith("["):
                    break
                if not s.startswith(";"):
                    block.append(s.split(";")[0].strip())
                i += 1
            for j in range(len(block) - 1):
                a, b = normalize_name(block[j]), normalize_name(block[j + 1])
                if a and b:
                    orders.append((a, b))
            continue
        m = re.match(r'^\s*ORDER\s+"([^"]+)"\s+"([^"]+)"', lines[i], re.I)
        if m:
            orders.append((normalize_name(m.group(1)), normalize_name(m.group(2))))
        i += 1
    return orders


def parse_user_suggested_orders(text: str) -> list[tuple[str, str]]:
    orders: list[tuple[str, str]] = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith(";"):
            continue
        m = re.match(r'^\s*ORDER\s+"([^"]+)"\s+"([^"]+)"', s, re.I)
        if m:
            orders.append((normalize_name(m.group(1)), normalize_name(m.group(2))))
            continue
        m = re.match(r"^\s*ORDER:\s*(.+?)\s+BEFORE\s+(.+?)\s*(?:;|$)", s, re.I)
        if m:
            orders.append((normalize_name(m.group(1)), normalize_name(m.group(2))))
            continue
        m = re.match(r"^\s*ORDER:\s*(.+?)\s+AFTER\s+(.+?)\s*(?:;|$)", s, re.I)
        if m:
            # A AFTER B => B before A
            orders.append((normalize_name(m.group(2)), normalize_name(m.group(1))))
            continue
        # ORDER: a b c d chain (space-separated plugin names)
        m = re.match(r"^\s*ORDER:\s*([A-Za-z0-9_'\-\.]+\.(?:esp|esm|esl)(?:\s+[A-Za-z0-9_'\-\.]+\.(?:esp|esm|esl))+)\s*(?:;|$)", s, re.I)
        if m:
            parts = re.findall(r"[\w'\-\.]+\.(?:esp|esm|esl)", m.group(1), re.I)
            for j in range(len(parts) - 1):
                orders.append((normalize_name(parts[j]), normalize_name(parts[j + 1])))
    return orders


def resolve_plugin(pattern: str, plugins: list[str]) -> str | None:
    pat = pattern.lower().strip()
    if not pat:
        return None
    exact = [p for p in plugins if p.lower() == pat]
    if len(exact) == 1:
        return exact[0]
    if pat.endswith(".esp") or pat.endswith(".esm") or pat.endswith(".esl"):
        stem = Path(pat).stem.lower()
        stem_hits = [p for p in plugins if Path(p).stem.lower() == stem]
        if len(stem_hits) == 1:
            return stem_hits[0]
    contains = [p for p in plugins if pat in p.lower()]
    if len(contains) == 1:
        return contains[0]
    return None


def topo_sort(plugins: list[str], edges: list[tuple[str, str]]) -> list[str]:
    """Stable topological sort; edges mean (before, after) => before loads earlier."""
    idx = {p: i for i, p in enumerate(plugins)}
    adj: dict[str, set[str]] = defaultdict(set)
    indeg = {p: 0 for p in plugins}

    for before_pat, after_pat in edges:
        a = resolve_plugin(before_pat, plugins)
        b = resolve_plugin(after_pat, plugins)
        if not a or not b or a == b:
            continue
        if b not in adj[a]:
            adj[a].add(b)
            indeg[b] += 1

    ready = sorted([p for p in plugins if indeg[p] == 0], key=lambda p: idx[p])
    result: list[str] = []
    while ready:
        ready.sort(key=lambda p: idx[p])
        node = ready.pop(0)
        result.append(node)
        for nei in sorted(adj[node], key=lambda p: idx[p]):
            indeg[nei] -= 1
            if indeg[nei] == 0:
                ready.append(nei)

    if len(result) < len(plugins):
        for p in plugins:
            if p not in result:
                result.append(p)
    return result


# Hard constraints from bs files audits + cursorules live docs (highest priority)
MANUAL_BEFORE_AFTER: list[tuple[str, str, str]] = [
    ("Better Clothes Complete.ESP", "Better Clothes Complete - Bodypart Race Fix.ESP", "MERGE_RULES / BODY"),
    ("Holidays Across Tamriel - Vvardenfell.esp", "Holidays Across Tamriel - Vvardenfell - RR Holamayan mod.esp", "HAT"),
    ("Passage of Prayers - Full.ESP", "Holidays Across Tamriel - Vvardenfell - RR Holamayan mod.esp", "mlox group audit"),
    ("Odai - Lifeblood of Balmora.esp", "OLOB - Patch for Purists.esp", "OLOB docs"),
    ("KS_Julan_Ashlander Companion_3.0_beta.esp", "Julan in Tel Eurus.esp", "Julan v3"),
    ("KS_Julan_Ashlander Companion_3.0_beta.esp", "Julan and TR patch.esp", "Julan v3"),
    ("Uvirith's Legacy_3.53.esp", "Uvirith's Legacy 3.53 Sorrow heart of tel fyr patch.ESP", "UL docs"),
    ("The Imperial Dwemer Society.ESP", "Expansions Integrated - Fewer BM Creatures.esp", "mlox"),
    ("GoldbrandReforged.ESP", "TheHennigbrand.ESP", "artifact quest chain"),
    ("Grandfather Frost - TOTSP.ESP", "Thirsk Expanded for TOTSP.ESP", "mlox_user_suggested TOTSP"),
    ("Written in the Stars.esp", "On the Cusp.ESP", "birthsign stack"),
    ("On the Cusp.ESP", "astrologer and nightsky.esp", "birthsign stack"),
    ("VFWE_MD_Magekey_Definition_Fix.ESP", "Merged Objects.esp", "merge tail"),
    ("VFWE_key_vivec_jeweller_Definition_Fix.ESP", "Merged Objects.esp", "merge tail"),
    ("Merged Objects.esp", "VFWE_merged_objects_fix.ESP", "VFWE_MERGED_FIX"),
    ("mwse_Containers.esp", "Merged Objects.esp", "MERGE_BEHAVIOR_NOTE"),
    ("Merged Objects.esp", "LGNPC_TelMora - OAAB_Tel Mora.esp", "TES3Merge exclude"),
    ("R3 - Core - no pickpocket.esp", "R3 - Optional - No Magic Insufficient Charge Messagebox.esp", "KADO_INSTALL"),
    ("R3 - Optional - No Magic Insufficient Charge Messagebox.esp", "R3 - Optional - Morag Tong Polished.esp", "KADO_INSTALL"),
    ("Magicka Expanded.ESP", "LeechFx - Implementations.ESP", "MERGE_RULES"),
    ("Landscape Waterfalls MW (OTR).ESP", "LWMW Seamless Patch.esp", "MERGE_RULES"),
    ("Tamriel_Data.esm", "TR_Mainland.esm", "cursorules"),
    ("OAAB_Data.esm", "OAAB_Saplings.esm", "mlox"),
    ("Bustling Vivec.ESP", "RP_Bustling_VIvec_for_BCoM.ESP", "mlox_user_suggested"),
    ("Improved Inns Expanded.esp", "Entertainers Expanded.esp", "mlox_user_suggested"),
    ("The Doors of Oblivion 1.4.esp", "Doors of Oblivion+TOTSP Patch.esp", "mlox_user_suggested"),
    ("The Doors of Oblivion 1.4.esp", "The Doors of Oblivion 1.4 - Script Fix.esp", "archived analysis"),
    ("Uvirith's Legacy_3.53.esp", "UL_-_OAAB_Tel_Mora_Patch.esp", "LGNPC_TELMORA"),
    ("OAAB_Tel Mora.ESP", "LGNPC_TelMora.esp", "LGNPC_TELMORA"),
    ("LGNPC_TelMora.esp", "LGNPC_TelMora - OAAB_Tel Mora.esp", "LGNPC_TELMORA"),
    ("RPNR_Skywind_Style_Arena.esp", "RoaringArena.ESP", "ROARING_ARENA"),
    ("RP_Arena_Backstage.ESP", "RoaringArena.ESP", "ROARING_ARENA"),
    ("BCOM Rocky West Gash.esp", "Caldera Priory.ESP", "cursorules"),
    ("WhiteSuran2_MD_Edition.esp", "Temple Master.ESP", "mlox"),
    ("Temple Master.ESP", "Temple Master_Bell Towers_WS2 Patch.ESP", "mlox"),
    ("CasinoGambling.esp", "CasinoGambling - WhiteSuran Patch.ESP", "prior audit"),
    ("Nine-holes - Core.esp", "Nine-holes - Dagon Fel, The End of the World.esp", "prior audit"),
    ("Wares-base.esm", "Wares_traders.ESP", "MERGE_RULES"),
    ("Tools of the Secret Master.esp", "R3 - Core - no pickpocket.esp", "master testing doc"),
    ("TLAD Full - Still - Original Colors.esp", "Glowing Flames - TrueLightsAndDarkness Tweaks.ESP", "lighting tail"),
    ("TheMidnightOil.ESP", "L.O.L.ESP", "load_order_categorized"),
    ("Ebonheart_Underworks.esp", "Ebonheart_Underworks - Disable Rebirth Question.esp", "mlox"),
    ("Better Bodies.esp", "Divine Eater Redux.ESP", "body stack"),
    ("LGNPC_NoLore.esp", "LGNPC_TelUvirith.esp", "LGNPC"),
    ("Uvirith's Legacy_3.53.esp", "ROHT_2_0_8.ESP", "telvanni docs"),
    ("ROHT_2_0_8.ESP", "UL_3.5_RoHT_1.52_Add-on.esp", "telvanni docs"),
]

REMOVE_PLUGINS = {
    "adamantiumarmor.esp",  # LeFemm conflict — keep LeFemm only (not in list)
    "Julan and Welcome Home.esp",
    "Julan and Undercity patch.esp",
    "Julan and DEG Redaynia patch.ESP",
    "Julan and SME patch.esp",
    "Julan and VWE patch.ESP",
}

ADD_PLUGINS = [
    "R3 - Optional - No Magic Insufficient Charge Messagebox.esp",
]


def collect_mlox_edges() -> list[tuple[str, str]]:
    edges: list[tuple[str, str]] = []
    for path in (MLOX_BASE, MLOX_USER_MODS, MLOX_USER_SUG):
        if path.exists():
            edges.extend(parse_mlox_order_blocks(path.read_text(encoding="utf-8", errors="replace")))
    if MLOX_USER_SUG.exists():
        edges.extend(parse_user_suggested_orders(MLOX_USER_SUG.read_text(encoding="utf-8", errors="replace")))
    return edges


def move_before(plugins: list[str], name: str, before_name: str) -> None:
    if name not in plugins or before_name not in plugins:
        return
    plugins.remove(name)
    plugins.insert(plugins.index(before_name), name)


def move_after(plugins: list[str], name: str, after_name: str) -> None:
    if name not in plugins or after_name not in plugins:
        return
    plugins.remove(name)
    plugins.insert(plugins.index(after_name) + 1, name)


def post_process(plugins: list[str], changes: list[str]) -> None:
    """Deterministic fixes topo sort cannot guarantee (competing edges / cycles)."""
    ks = resolve_plugin("KS_Julan_Ashlander Companion_3.0_beta.esp", plugins)
    if ks:
        julan_patches = [p for p in plugins if "julan" in p.lower() and p != ks]
        if julan_patches:
            first = min(julan_patches, key=lambda p: plugins.index(p))
            if plugins.index(ks) > plugins.index(first):
                move_before(plugins, ks, first)
                changes.append(f"POST: {ks} moved before all Julan patches")

  # R3 optional plugins belong immediately after the R3 stack
    r3_anchor = resolve_plugin("R3 - Spells & Potions.esp", plugins)
    if r3_anchor:
        r3_opt_order = [
            "R3 - Optional - No Magic Insufficient Charge Messagebox.esp",
            "R3 - Optional - Morag Tong Polished.esp",
        ]
        r3_opts = [p for name in r3_opt_order if (p := resolve_plugin(name, plugins))]
        insert_at = plugins.index(r3_anchor) + 1
        for opt in r3_opts:
            if opt in plugins:
                plugins.remove(opt)
        for opt in r3_opts:
            plugins.insert(insert_at, opt)
            insert_at += 1
        if r3_opts:
            changes.append(f"POST: R3 optionals grouped after {r3_anchor}")

    # Merge tail — exact end-game sequence
    tail_chain = [
        "mwse_Containers.esp",
        "Merged Objects.esp",
        "VFWE_merged_objects_fix.ESP",
    ]
    post_merge = [
        "LGNPC_TelMora - OAAB_Tel Mora.esp",
        "SecretsOfTheCrystalCity.esp",
        "Library of Vivec Overhaul - Full.esp",
        "Library of Vivec Overhaul - Full - Dialogue Fix.esp",
        "Julan in the Crystal City.ESP",
    ]
    tail_plugins = [resolve_plugin(t, plugins) for t in tail_chain + post_merge]
    tail_plugins = [p for p in tail_plugins if p]
    if len(tail_plugins) >= 3:
        for p in tail_plugins:
            if p in plugins:
                plugins.remove(p)
        plugins.extend(tail_plugins)
        changes.append("POST: merge tail reordered (mwse_Containers -> Merged Objects -> VFWE fix -> post-merge)")


def count_violations(plugins: list[str], edges: list[tuple[str, str]]) -> list[str]:
    idx = {p.lower(): i for i, p in enumerate(plugins)}
    bad: list[str] = []
    seen: set[tuple[str, str]] = set()
    for a_pat, b_pat in edges:
        key = (a_pat.lower(), b_pat.lower())
        if key in seen:
            continue
        seen.add(key)
        a = resolve_plugin(a_pat, plugins)
        b = resolve_plugin(b_pat, plugins)
        if a and b and idx[a.lower()] > idx[b.lower()]:
            bad.append(f"{a} should be BEFORE {b}")
    return bad


def main() -> None:
    plugins = load_plugins(SOURCE)
    original = plugins[:]
    changes: list[str] = []

    for rem in REMOVE_PLUGINS:
        hits = [p for p in plugins if p.lower() == rem.lower()]
        for h in hits:
            plugins.remove(h)
            changes.append(f"REMOVED (orphan/conflict): {h}")

    for add in ADD_PLUGINS:
        if not any(p.lower() == add.lower() for p in plugins):
            plugins.append(add)
            changes.append(f"ADDED (KADO_INSTALL): {add}")

    mlox_edges = collect_mlox_edges()
    manual_edges = [(a, b) for a, b, _ in MANUAL_BEFORE_AFTER]
    all_edges = manual_edges + mlox_edges

    before_v = count_violations(plugins, manual_edges)
    plugins = topo_sort(plugins, all_edges)
    post_process(plugins, changes)
    after_v = count_violations(plugins, manual_edges)

    # MO2 export format
    out_lines = ["# This file was automatically generated by Mod Organizer.", *plugins]
    OUTPUT.write_text("\n".join(out_lines) + "\n", encoding="utf-8")

    moved = sum(1 for i, p in enumerate(plugins) if i >= len(original) or (i < len(original) and original[i] != p))

    report: list[str] = [
        "LOAD ORDER MASTER REORDER — 2026-07-03",
        f"Source: {SOURCE}",
        f"Output (restore in MO2): {OUTPUT}",
        "",
        "Process:",
        "  1. mlox_base.txt + mlox_user.txt + mlox_user_suggested.txt ORDER rules",
        "  2. Manual constraints from bs files audits / MERGE_RULES / live docs",
        "  3. Stable topological sort (original index tie-break)",
        "  Note: plox.exe not in workspace — post-plox manual fixes applied from GROUP audit",
        "",
        f"Plugins: {len(original)} -> {len(plugins)}",
        "",
        "Panel changes:",
    ]
    report.extend(f"  - {c}" for c in changes)
    report.append("")
    report.append(f"Manual rule violations before: {len(before_v)}")
    report.append(f"Manual rule violations after:  {len(after_v)}")
    if after_v:
        report.append("")
        report.append("Remaining manual violations:")
        for v in after_v[:30]:
            report.append(f"  ! {v}")
    report.append("")
    report.append("Key fixes applied:")
    for _, _, note in MANUAL_BEFORE_AFTER[:20]:
        report.append(f"  - {note}")
    report.append("  - (full list in tools/build_master_loadorder.py MANUAL_BEFORE_AFTER)")

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")

    print(f"Wrote {OUTPUT}")
    print(f"Wrote {REPORT}")
    print(f"Plugins: {len(plugins)} | manual violations: {len(before_v)} -> {len(after_v)}")


if __name__ == "__main__":
    main()
