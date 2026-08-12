"""Full load-order audit vs cursorules live docs + bs files research."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
LOADORDER = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
)
OUT = ROOT / "bs files" / "LOADORDER_FULL_AUDIT_2026_07.txt"

# --- Rule sources: (id, description, before_pattern, after_pattern, source_file) ---
MANUAL_RULES: list[tuple[str, str, str, str, str]] = [
    # merge / VFWE (VFWE_MERGED_FIX, ERRORS_DEEP_DIVE, MERGE_RULES)
    ("merge-vfwe", "Merged Objects before VFWE_merged_objects_fix", "Merged Objects", "VFWE_merged_objects_fix", "VFWE_MERGED_FIX_AND_GC_2026_03.txt"),
    ("merge-last", "Merged Objects near end (after most content)", "mwse_Containers", "Merged Objects", "MERGE_BEHAVIOR_NOTE.txt"),
    # body (BODY_MOD_PLACEMENT, body_mods_conflict_report)
    ("bcc-fix", "Better Clothes Complete before Bodypart Race Fix", "Better Clothes Complete.ESP", "Bodypart Race Fix", "BODY_MOD_PLACEMENT_2026_03.txt"),
    ("bb-divine", "Better Bodies before Divine redux", "Better Bodies.esp", "Divine Eater", "body_mods_conflict_report.txt"),
    # caldera / BCOM standalone (cursorules example)
    ("bcom-priory", "BCOM Rocky West Gash before Caldera Priory", "BCOM Rocky West Gash", "Caldera Priory", "cursorules + mlox"),
    ("ebonheart", "Ebonheart Underworks before Disable Rebirth Q", "Ebonheart_Underworks.esp", "Disable Rebirth", "mlox"),
    # odai / olob
    ("odai-olob", "Odai Lifeblood before OLOB patch", "Odai - Lifeblood", "OLOB - Patch for Purists", "STANDALONE_BCOM + OLOB docs"),
    # holidays
    ("hat-base-rr", "HAT Vvardenfell base before RR Holamayan patch", "Holidays Across Tamriel - Vvardenfell.esp", "RR Holamayan", "load_order_tweaked_mlox_notes"),
    ("hat-mainland", "HAT Vvardenfell before Mainland", "Holidays Across Tamriel - Vvardenfell.esp", "Holidays Across Tamriel - Mainland", "mlox"),
    # tel mora / LGNPC
    ("oaab-telmora", "OAAB Tel Mora before LGNPC Tel Mora base", "OAAB_Tel Mora.ESP", "LGNPC_TelMora.esp", "LGNPC_TELMORA_PLACEMENT.txt"),
    ("lgnpc-telmora-patch", "LGNPC Tel Mora base before OAAB patch", "LGNPC_TelMora.esp", "LGNPC_TelMora - OAAB", "LGNPC_TELMORA_PLACEMENT.txt"),
    ("ul-telmora", "Uvirith Legacy before UL OAAB Tel Mora patch", "Uvirith's Legacy_3.53", "UL_-_OAAB_Tel_Mora", "LGNPC_TELMORA_PLACEMENT.txt"),
    ("lgnpc-nolore", "LGNPC_NoLore first among LGNPC", "LGNPC_NoLore.esp", "LGNPC_TelUvirith", "LGNPC_TELMORA_PLACEMENT.txt"),
    # UL sorrow heart
    ("ul-base-sorrow", "UL 3.53 base before Sorrow Heart patch", "Uvirith's Legacy_3.53.esp", "Sorrow heart of tel fyr", "telvanni docs"),
    # white suran
    ("ws-temple", "WhiteSuran2 before Temple Master", "WhiteSuran2_MD_Edition", "Temple Master.ESP", "mlox + testing doc"),
    ("ws-bell", "Temple Master before Bell Towers patch", "Temple Master.ESP", "Bell Towers_WS2", "mlox"),
    # arena (ROARING_ARENA_LOADORDER_ANALYSIS)
    ("arena-vis", "Arena visuals before RoaringArena.ESP", "RPNR_Skywind_Style_Arena", "RoaringArena.ESP", "ROARING_ARENA_LOADORDER_ANALYSIS.txt"),
    ("arena-backstage", "RP Arena Backstage before RoaringArena.ESP", "RP_Arena_Backstage", "RoaringArena.ESP", "ROARING_ARENA_LOADORDER_ANALYSIS.txt"),
    # doors oblivion
    ("doo-base-totsp", "DoO 1.4 before TOTSP patch", "The Doors of Oblivion 1.4.esp", "Doors of Oblivion+TOTSP", "missing_patches"),
    ("doo-script", "DoO 1.4 before Script Fix", "The Doors of Oblivion 1.4.esp", "Doors of Oblivion 1.4 - Script Fix", "archived analysis"),
    # julan
    ("julan-base", "KS_Julan before Julan patches", "KS_Julan_Ashlander", "Julan and DoO", "julan_version_compatibility_analysis.txt"),
    # RRR (master morrowind modding testing / KADO_INSTALL)
    ("rrr-core-morag", "RRR Core before Morag Tong optional", "R3 - Core", "Morag Tong Polished", "master morrowind modding testing.txt"),
    # artifacts
    ("gold-henn", "Goldbrand before Hennigbrand", "GoldbrandReforged", "TheHennigbrand", "prior audit + quest chain"),
    # lighting (load_order_categorized / hybrid)
    ("glow-tlad", "Glowing Flames TLAD tweak after TLAD Full", "TLAD Full", "Glowing Flames - TrueLightsAndDarkness", "load_order_categorized.txt"),
    ("midnight-lol", "Midnight Oil before L.O.L.", "TheMidnightOil", "L.O.L.ESP", "load_order_categorized.txt"),
    # esm framework
    ("td-tr", "Tamriel_Data before TR_Mainland", "Tamriel_Data.esm", "TR_Mainland.esm", "cursorules + mlox"),
    ("oaab-saplings", "OAAB_Data before OAAB_Saplings", "OAAB_Data.esm", "OAAB_Saplings.esm", "mlox"),
    # casino
    ("casino-ws", "CasinoGambling base before WhiteSuran patch", "CasinoGambling.esp", "CasinoGambling - WhiteSuran", "prior audit"),
    # nine-holes
    ("nh-core", "Nine-holes Core before location plugins", "Nine-holes - Core", "Nine-holes - Dagon Fel", "prior audit"),
    # wares
    ("wares-base", "Wares-base.esm before Wares_traders", "Wares-base.esm", "Wares_traders", "MERGE_RULES Tea/Wares"),
    # imperial dwemer / expansions (mlox violation from prior scan)
    ("ids-exp", "Imperial Dwemer Society before Expansions Integrated", "The Imperial Dwemer Society", "Expansions Integrated", "mlox"),
    # containers
    ("containers-extended", "mwse_Containers before merge (Lua extended is MO2-only)", "mwse_Containers.esp", "Merged Objects", "prior container stack audit"),
    # secret master / RRR
    ("sm-rrr", "Secret Master plugins before RRR (RRR wins prices)", "Tools of the Secret Master", "R3 - Core", "master morrowind modding testing.txt"),
]

# Plugins that should be present per our docs
REQUIRED_PLUGINS: list[tuple[str, str]] = [
    ("R3 - Optional - No Magic Insufficient Charge Messagebox", "Remastered Rebalance KADO_INSTALL.txt"),
    ("VFWE_MD_Magekey_Definition_Fix", "VFWE_KEY_NPC + ERRORS_DEEP_DIVE"),
    ("VFWE_key_vivec_jeweller_Definition_Fix", "VFWE_KEY_NPC + ERRORS_DEEP_DIVE"),
]

# CONFLICT pairs from our docs (both enabled = flag)
CONFLICT_PAIRS: list[tuple[str, str, str]] = [
    ("LeFemmArmor.esp", "adamantiumarmor.esp", "body_mods_conflict_report + mlox_user_suggested"),
    ("BCOM_White_Suran", "WhiteSuran2", "mlox — use standalone WhiteSuran2 only"),
]

# TES3Merge exclusions (should load AFTER Merged Objects or not be merged)
MERGE_EXCLUDE_LOAD_AFTER: list[tuple[str, str]] = [
    ("LGNPC_TelMora - OAAB_Tel Mora.esp", "TES3Merge.ini — excluded from merge"),
    ("Beware the Sixth House - Dagoth Ur Voice Addon", "ERRORS_DEEP_DIVE — load after Merged Objects"),
]

@dataclass
class Finding:
    severity: str  # FAIL, WARN, OK, INFO
    category: str
    message: str
    source: str


def load_plugins() -> list[str]:
    out = []
    for line in LOADORDER.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def find_plugin(pattern: str, plugins: list[str], idx: dict[str, int]) -> tuple[str | None, int | None]:
    pat = pattern.lower()
    for p in plugins:
        if pat in p.lower():
            return p, idx[p.lower()]
    return None, None


def check_order(before: str, after: str, plugins: list[str], idx: dict[str, int]) -> tuple[str, int | None, str, int | None, bool | None]:
    a, ap = find_plugin(before, plugins, idx)
    b, bp = find_plugin(after, plugins, idx)
    if a is None or b is None:
        return a or before, ap, b or after, bp, None
    return a, ap, b, bp, ap < bp


def main() -> None:
    plugins = load_plugins()
    idx = {p.lower(): i + 1 for i, p in enumerate(plugins)}
    findings: list[Finding] = []

    findings.append(Finding("INFO", "meta", f"Plugins in live MO2 loadorder: {len(plugins)}", "loadorder.txt"))

    for rid, desc, before, after, src in MANUAL_RULES:
        a, ap, b, bp, ok = check_order(before, after, plugins, idx)
        if ok is None:
            if ap or bp:
                findings.append(Finding("INFO", "order-skip", f"{desc}: only one plugin present ({before} / {after})", src))
            continue
        if ok:
            findings.append(Finding("OK", "order", f"{desc}: {a} (#{ap}) → {b} (#{bp})", src))
        else:
            findings.append(Finding("FAIL", "order", f"{desc}: {a} (#{ap}) should load BEFORE {b} (#{bp}) — currently reversed", src))

    for pat, src in REQUIRED_PLUGINS:
        name, pos = find_plugin(pat, plugins, idx)
        if name:
            findings.append(Finding("OK", "required", f"Present: {name} (#{pos})", src))
        else:
            findings.append(Finding("WARN", "required", f"Missing expected plugin matching '{pat}'", src))

    for a_pat, b_pat, src in CONFLICT_PAIRS:
        a, ap = find_plugin(a_pat, plugins, idx)
        b, bp = find_plugin(b_pat, plugins, idx)
        if a and b:
            findings.append(Finding("WARN", "conflict", f"Both enabled: {a} (#{ap}) + {b} (#{bp})", src))

    for pat, src in MERGE_EXCLUDE_LOAD_AFTER:
        name, pos = find_plugin(pat, plugins, idx)
        mo, mpos = find_plugin("Merged Objects", plugins, idx)
        if name and mo and pos < mpos:
            findings.append(Finding("WARN", "merge", f"{name} (#{pos}) loads before Merged Objects (#{mpos}) — {src}", src))
        elif name and mo:
            findings.append(Finding("OK", "merge", f"{name} (#{pos}) after Merged Objects (#{mpos})", src))

    # Parse mlox_user_suggested ORDER lines
    sug = ROOT / "mlox_user_suggested.txt"
    if sug.exists():
        for line in sug.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r'^\s*ORDER\s+"([^"]+)"\s+"([^"]+)"', line, re.I)
            if m:
                a, ap, b, bp, ok = check_order(m.group(1), m.group(2), plugins, idx)
                if ok is False:
                    findings.append(Finding("FAIL", "mlox_user_suggested", f'ORDER "{m.group(1)}" before "{m.group(2)}" violated', "mlox_user_suggested.txt"))
                elif ok is True:
                    findings.append(Finding("OK", "mlox_user_suggested", f'ORDER OK: {a} (#{ap}) before {b} (#{bp})', "mlox_user_suggested.txt"))

    # Check mlox_block_crosscheck known gaps
    block_notes = [
        ("Adjustable Magicka Regen", "birthsign mods", "mlox_block_crosscheck — verify vs WITS/On the Cusp"),
        ("XE Sky Variations", "Watch the Skies", "mlox_block_crosscheck — disable XE Sky if using WtS"),
    ]
    for a_pat, b_pat, src in block_notes:
        a, ap = find_plugin(a_pat, plugins, idx)
        if a:
            findings.append(Finding("INFO", "block-note", f"Enabled {a} (#{ap}): {src}", "mlox_block_crosscheck_report.txt"))

    # RRR plugin count
    rrr = [p for p in plugins if "R3 -" in p or p.startswith("R3 ")]
    if len(rrr) < 8:
        findings.append(Finding("WARN", "rrr", f"RRR plugins: {len(rrr)}/8 expected (KADO_INSTALL)", "master morrowind modding testing.txt"))
    else:
        findings.append(Finding("OK", "rrr", f"RRR plugins: {len(rrr)} enabled", "KADO_INSTALL"))

    # Write report
    lines: list[str] = []
    lines.append("LOAD ORDER FULL AUDIT — live MO2 vs cursorules + bs files")
    lines.append(f"Source loadorder: {LOADORDER}")
    lines.append(f"Generated by: tools/audit_loadorder_full.py")
    lines.append("")

    for sev in ("FAIL", "WARN", "OK", "INFO"):
        bucket = [f for f in findings if f.severity == sev]
        if not bucket and sev == "OK":
            continue
        lines.append("=" * 72)
        lines.append(f"{sev} ({len(bucket)})")
        lines.append("=" * 72)
        for f in bucket:
            lines.append(f"[{f.category}] {f.message}")
            lines.append(f"  → {f.source}")
        lines.append("")

    # Family summary from load order
    lines.append("=" * 72)
    lines.append("MOD FAMILY POSITIONS (quick reference)")
    lines.append("=" * 72)
    families = [
        ("Holidays", r"Holidays Across"),
        ("Better Clothes", r"Better Clothes"),
        ("Merge tail", r"VFWE_merged|Merged Objects|Definition_Fix"),
        ("RRR + artifacts", r"R3 -|Goldbrand|Hennigbrand"),
        ("Julan", r"KS_Julan|Julan "),
        ("UL", r"Uvirith's Legacy|UL_"),
        ("Tel Mora", r"OAAB_Tel Mora|LGNPC_TelMora|UL_-_OAAB_Tel"),
        ("Arena", r"RPNR_Skywind|RP_Arena|RoaringArena"),
        ("Lighting", r"TheMidnightOil|L\.O\.L|TLAD|Glowing Flames"),
        ("DoO", r"Doors of Oblivion|Imperial Dwemer|Expansions Integrated"),
    ]
    for fname, pat in families:
        lines.append(f"\n--- {fname} ---")
        for i, p in enumerate(plugins):
            if re.search(pat, p, re.I):
                lines.append(f"  {i+1:4d}  {p}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    fails = sum(1 for f in findings if f.severity == "FAIL")
    warns = sum(1 for f in findings if f.severity == "WARN")
    print(f"Wrote {OUT}")
    print(f"FAIL={fails} WARN={warns} OK={sum(1 for f in findings if f.severity=='OK')}")


if __name__ == "__main__":
    main()
