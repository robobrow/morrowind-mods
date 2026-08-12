#!/usr/bin/env python3
"""Audit visual/optimizer ESP order (top=first, bottom=last/wins)."""
from __future__ import annotations

from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
REPORT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\VISUAL_LOADORDER_AUDIT_2026_07_03.txt")


def load_plugins(path: Path) -> list[str]:
    return [
        l.strip()
        for l in path.read_text(encoding="utf-8", errors="replace").splitlines()
        if l.strip() and not l.startswith("#")
    ]


def find_idx(plugins: list[str], needle: str) -> int | None:
    n = needle.lower()
    for i, p in enumerate(plugins):
        if n in p.lower():
            return i
    return None


def check_before(plugins: list[str], label: str, a: str, b: str) -> str:
    ia, ib = find_idx(plugins, a), find_idx(plugins, b)
    if ia is None:
        return f"MISSING-A  {label}: {a}"
    if ib is None:
        return f"MISSING-B  {label}: {b}"
    if ia < ib:
        return f"PASS       {label}: #{ia+1} before #{ib+1}"
    return f"FAIL       {label}: #{ia+1} {plugins[ia]} AFTER #{ib+1} {plugins[ib]}"


def main() -> None:
    plugins = load_plugins(PROFILE / "loadorder.txt")
    idx = {p.lower(): i + 1 for i, p in enumerate(plugins)}

    mlines = (PROFILE / "modlist.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    enabled = [l[1:].strip() for l in mlines if l.startswith("+")]
    ui_weak_to_strong = list(reversed(enabled))

    visual_left_keys = [
        "morrowind optimization", "intelligent textures", "project atlas", "graphic herbalism",
        "epic plants", "remiros", "vurt", "glowing flames", "ilfas", "improved lights",
        "glow in the dahrk", "dunmer lanterns", "midnight oil", "tlad", "l.o.l",
        "landscape waterfalls", "waterfalls tweaks", "mge xe shader", "step shaders",
        "krokantor", "underwater effects vurt", "elegant hlaalu", "mvr", "apel",
        "gh patches", "glass glowset", "correct meshes", "better meshes", "properly smoothed",
        "landmarks", "flora glow", "graht", "balmirak", "oaab_data hd", "oaab full upscale",
    ]

    rules = [
        ("TOTSP PfP before GITD RR", "totsp_patch_for_purists", "gitd_wl_rr_interiors"),
        ("GITD RR before groundcover band", "gitd_wl_rr_interiors", "vurt's groundcover - reeds"),
        ("Vurt reeds before Rem_BC", "vurt's groundcover - reeds", "rem_bc.esp"),
        ("Vurt BC GC before Rem_BC", "vurt's groundcover - bc, ai, wg, gl", "rem_bc.esp"),
        ("Vurt corals early in GC band", "vurt's corals", "rem_bc.esp"),
        ("Wares random after groundcover", "rem_bcbrak", "wares_vanilla_random_lists"),
        ("Vurt Northern Ashlands before BC trees ESP", "vurt's northern ashlands", "vurt's bc tree replacer"),
        ("IIE before CAG", "improved inns expanded.esp", "concept art gnisis - lightweight"),
        ("Entertainers before CAG", "entertainers expanded.esp", "concept art gnisis - lightweight"),
        ("CAG before EE Gnisis patch", "concept art gnisis - lightweight", "ee_gnisis patch"),
        ("EE patch before Mamaea", "ee_gnisis patch", "mamaea awakened.esp"),
        ("CAG before Mamaea", "concept art gnisis - lightweight", "mamaea awakened.esp"),
        ("Mamaea before MEC-MA", "mamaea awakened.esp", "mec - ma patch.esp"),
        ("Mamaea before RR Gnisis arch", "mamaea awakened.esp", "rr_gnisis_arch"),
        ("CAG before Reclaim Gnisis", "concept art gnisis - lightweight", "reclaim gnisis bcom"),
        ("Landscape waterfalls before tweaks", "landscape waterfalls mw", "waterfalls tweaks.esp"),
        ("Waterfalls before companion block", "waterfalls tweaks.esp", "oiia.esp"),
        ("Flora Glow before Vurt BC trees (mlox)", "flora glow.esp", "vurt's bc tree replacer"),
        ("Better Clothes before race fix", "better clothes complete.esp", "bodypart race fix"),
        ("Midnight Oil before GF-TLAD tweak", "themidnightoil.esp", "glowing flames - truelightsanddarkness"),
        ("TLAD Ambient before GF-TLAD tweak", "tlad ambient.esp", "glowing flames - truelightsanddarkness"),
        ("LOL before TLAD Full Still", "l.o.l.esp", "tlad full - still"),
        ("Rocky Azuras before Apel fix", "rockyazurascoast.esp", "apel's_asura_coast_fix"),
        ("White Suran MD before vurt patch", "whitesuran2_md_edition", "whitesuran2_patch_vurt"),
        ("Landmarks after BoV patchfix (late utility)", "bov_patchfix_water_height", "landmarks - for bloodmoon"),
    ]

    left_rules = [
        ("MOP weak (early in UI)", "morrowind optimization patch", None),
        ("Intelligent before Atlas (UI)", "intelligent textures", "project atlas"),
        ("Atlas before Epic Plants (UI)", "project atlas", "epic plants"),
        ("GF before ILFAS (UI: GF higher/weaker)", "glowing flames", "improved lights for all shaders"),
        ("ILFAS before Dunmer Lanterns (UI)", "improved lights for all shaders", "dunmer lanterns replacer"),
        ("Elegant Hlaalu before MVR (UI)", "elegant hlaalu", "vurt's morrowind visual resurgence"),
        ("Remiros GC before Vurt GC (UI)", "remiros' groundcover", "vurt's groundcover"),
        ("Vurt GC before Vurt land textures (UI)", "vurt's groundcover", "vurt's groundcover land textures"),
        ("CAG below Mamaea mod (UI: CAG stronger)", "mamaea awakened", "lightweight concept art gnisis"),
    ]

    visual_esp_keys = [
        "graht", "groundcover", "vurt", "rem_", "corals", "balmirak", "gitd", "glow", "flora",
        "landscape waterfall", "waterfall", "whitesuran2_patch_vurt", "apel", "shrine_overhaul",
        "psy_iron", "glowing_mines", "glowing atronach", "northern ashlands", "bc tree", "landmarks",
        "rockyazuras", "concept art gnisis", "ee_gnisis", "midnightoil", "tlad", "l.o.l",
        "glowing flames", "better clothes", "divine dreugh", "mobalmirak", "astrology shrines",
        "luminous_lanes", "bccom rocky", "ascadia land", "ashfront sheogorad - grass",
    ]

    lines = [
        "Visual / Optimizer Load Order Audit",
        "Date: 2026-07-03",
        "Convention: RIGHT PANE / loadorder — top loads FIRST, bottom loads LAST (wins records).",
        "Convention: LEFT PANE / modlist — top WEAK, bottom STRONG (wins mesh/texture files).",
        f"Plugins: {len(plugins)} | Last: {plugins[-1]}",
        "",
        "=== RIGHT PANEL RULE CHECKS ===",
    ]
    pass_n = fail_n = 0
    for label, a, b in rules:
        r = check_before(plugins, label, a, b)
        lines.append(r)
        if r.startswith("PASS"):
            pass_n += 1
        elif r.startswith("FAIL"):
            fail_n += 1

    lines.extend(["", "=== LEFT PANEL RULE CHECKS (MO2 UI top->bottom) ==="])
    ui_idx = {m.lower(): i + 1 for i, m in enumerate(ui_weak_to_strong)}
    for label, a, b in left_rules:
        if b is None:
            i = ui_idx.get(a)
            lines.append(f"INFO       {label}: UI #{i}" if i else f"MISSING    {label}: {a}")
            continue
        ia, ib = ui_idx.get(a), ui_idx.get(b)
        if ia is None or ib is None:
            lines.append(f"MISSING    {label}")
        elif ia < ib:
            lines.append(f"PASS       {label}: UI #{ia} before #{ib}")
            pass_n += 1
        else:
            lines.append(f"FAIL       {label}: UI #{ia} AFTER #{ib}")
            fail_n += 1

    lines.extend(["", "=== VISUAL-ADJACENT ESPs (full list, top to bottom) ==="])
    for i, p in enumerate(plugins, 1):
        pl = p.lower()
        if any(k in pl for k in visual_esp_keys):
            lines.append(f"{i:4d}  {p}")

    lines.extend(["", "=== LEFT PANEL visual mods (UI top -> bottom) ==="])
    for i, m in enumerate(ui_weak_to_strong):
        if any(k in m.lower() for k in visual_left_keys):
            lines.append(f"{i+1:4d}  {m}")

    lines.extend([
        "",
        f"Summary: {pass_n} pass, {fail_n} fail (excluding MISSING/INFO)",
        "",
        "Note: MOP, Project Atlas, Intelligent Textures, GH meshes, most Vurt texture mods",
        "are PLUGINLESS — left panel order only, no ESP line.",
    ])

    text = "\n".join(lines) + "\n"
    REPORT.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
