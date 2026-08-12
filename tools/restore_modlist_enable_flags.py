#!/usr/bin/env python3
"""Restore intentional left-panel disable flags without bloating working list.

Order: reverse of a known MO2 modlist (display) -> working priority.
Flags: from flags-from backup (+/-), grass forced off, select Kado mods forced on.
Does NOT append orphan mods that aren't in the order source.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
WORKING = ROOT / "modlist_working.txt"
PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
LIVE = PROFILE / "modlist.txt"
DEFAULT_FLAGS_SRC = PROFILE / "modlist.txt.2026_07_13_03_09_12"
# Last modlist order before restore bloated working (still has Kado Flora entry)
DEFAULT_ORDER_SRC = PROFILE / "modlist.txt.bak_before_restore_2026_07_14_01_46_43"

FORCE_DISABLE = {
    "Project Cyrodiil Grass",
    "Remiros' Groundcover",
    "Remiros Groundcover Textures Improvement",
    "Vurt's Groundcover",
    "Vurt's Groundcover fix for Gnisis by Frankstahl",
    "Vurt's Groundcover Land Textures",
    "Tel Aruhn Chronicles - Grass Patch",
}

FORCE_ENABLE = {
    "Kado Flora Fauna Anim Fix (Syanide)",
    "Kado Arrille Trapdoor Flicker Fix",
    "Kado Moon Sugar Balmora Arrival Fix",
    "Kado Andromeda Fast Travel Fix",
}

GRASS_PLUGINS = {
    "Vurt's Groundcover - Reeds.esp",
    "Vurt's Groundcover - BC, AI, WG, GL.esp",
    "Vurt's Groundcover - The Ashlands.esp",
    "Rem_BC.esp",
    "Rem_AL.esp",
    "Rem_AC.esp",
    "Rem_AI.esp",
    "Rem_WGBRAK.esp",
    "REM_AC_No_Sheogorad.ESP",
    "Cyr_Grass.esp",
    "Vurt's Groundcover - Solstheim.esp",
    "Ashfront Sheogorad - Grass.esp",
    "Rem_GL.esp",
    "Rem_BCBRAK.esp",
}


def parse_modlist_order(path: Path) -> list[str]:
    """Return working-priority order (foundations first) from MO2 modlist (reversed)."""
    names: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if s.startswith(("+", "-")) and not s.startswith("*"):
            names.append(s[1:].strip())
    names.reverse()
    return names


def parse_flag_map(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if s.startswith(("+", "-")) and not s.startswith("*"):
            out[s[1:].strip()] = s[0]
    return out


def write_crlf(path: Path, lines: list[str]) -> None:
    path.write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8"))


def flag_for(name: str, flags: dict[str, str]) -> str:
    if name in FORCE_DISABLE:
        return "-"
    if name in FORCE_ENABLE:
        return "+"
    return flags.get(name, "+")


def ensure_kado_flora_in_order(names: list[str]) -> list[str]:
    kado = "Kado Flora Fauna Anim Fix (Syanide)"
    parent = "Flora and Fauna - MWSE"
    if kado in names:
        return names
    out = list(names)
    if parent in out:
        out.insert(out.index(parent) + 1, kado)
    else:
        out.append(kado)
    return out


def build_flagged(names: list[str], flags: dict[str, str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for name in names:
        if name in seen:
            continue
        seen.add(name)
        ordered.append(f"{flag_for(name, flags)}{name}")
    return ordered


def clean_loadorder_plugins(plugins: list[str]) -> list[str]:
    # Remove grass
    plugins = [p for p in plugins if p not in GRASS_PLUGINS]
    # Remove intentional left-disabled plugin orphans from merge-tail / end
    drop_tail = {
        "Cory - Dog Companion.esp",
        "Thirsk Expanded.esp",
        "Thirsk Expanded-TOTSP compatible.esp",
        "thirskexpandedv.esp",
    }
    plugins = [p for p in plugins if p not in drop_tail]
    # Ensure Julan Crystal City last
    jcc = "Julan in the Crystal City.ESP"
    if jcc in plugins:
        plugins = [p for p in plugins if p != jcc] + [jcc]
    return plugins


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--flags-from", type=Path, default=DEFAULT_FLAGS_SRC)
    ap.add_argument("--order-from", type=Path, default=DEFAULT_ORDER_SRC)
    ap.add_argument("--strip-grass-loadorder", action="store_true")
    ap.add_argument("--apply-loadorder", action="store_true")
    args = ap.parse_args()

    if not args.flags_from.is_file():
        raise FileNotFoundError(args.flags_from)
    order_src = args.order_from if args.order_from.is_file() else args.flags_from

    flags = parse_flag_map(args.flags_from)
    # Merge current live flags for any newer intentional toggles (except FORCE_*)
    if LIVE.is_file():
        live_flags = parse_flag_map(LIVE)
        for name, flag in live_flags.items():
            if name not in FORCE_DISABLE and name not in FORCE_ENABLE:
                # Prefer PRE for known intentional disables; keep live only for names missing in PRE
                if name not in flags:
                    flags[name] = flag

    names = ensure_kado_flora_in_order(parse_modlist_order(order_src))
    ordered = build_flagged(names, flags)

    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    if LIVE.is_file():
        bak = PROFILE / f"modlist.txt.bak_before_restore_{stamp}"
        shutil.copy2(LIVE, bak)
        print(f"Backup: {bak.name}")
    if WORKING.is_file():
        shutil.copy2(WORKING, WORKING.with_name(f"modlist_working.txt.bak_{stamp}"))

    write_crlf(WORKING, ordered)
    write_crlf(
        LIVE,
        [
            "# This file was automatically generated by Mod Organizer.",
            *reversed(ordered),
            "*DLC: Bloodmoon",
            "*DLC: Tribunal",
        ],
    )

    disabled = sum(1 for m in ordered if m.startswith("-"))
    print(f"Wrote modlist_working.txt + profile modlist.txt ({len(ordered)} mods, {disabled} disabled)")
    print("Grass/groundcover forced OFF:")
    for m in ordered:
        if m[1:] in FORCE_DISABLE:
            print(f"  {m}")

    if args.strip_grass_loadorder:
        live_lo = PROFILE / "loadorder.txt"
        plugins = [
            l.strip()
            for l in live_lo.read_text(encoding="utf-8", errors="replace").splitlines()
            if l.strip() and not l.startswith("#")
        ]
        before = len(plugins)
        plugins = clean_loadorder_plugins(plugins)
        out = PROFILE / f"loadorder.txt.{stamp}_no_grass"
        write_crlf(out, ["# This file was automatically generated by Mod Organizer.", *plugins])
        print(f"Wrote {out.name}: {before} -> {len(plugins)} plugins; last={plugins[-1]}")
        if args.apply_loadorder:
            return subprocess.call(
                [sys.executable, str(ROOT / "tools" / "apply_profile_loadorder.py"), "--source", out.name],
                cwd=str(ROOT),
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
