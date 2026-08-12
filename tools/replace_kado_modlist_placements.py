#!/usr/bin/env python3
"""Re-place renamed Kado mods in modlist_working + profile modlist (left panel only).

modlist_working: early = low priority; later = higher (below parent in UI).
profiles/.../modlist.txt: reverse of working (top of file = highest priority).
"""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

WORKING = Path(r"C:\Games\Steam\steamapps\common\Morrowind\modlist_working.txt")
PROFILE = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\modlist.txt"
)

# Exact disk folder names (Mods/)
# Placement: insert AFTER this working-line prefix (first match of line endswith / equals).
# Format: (flag, kado_name, after_anchor_substring_or_full)
# Anchors matched as: line.lstrip('+-') == anchor OR line.lstrip('+-').startswith(anchor)
# Prefer exact folder names from working file.

PLACEMENTS: list[tuple[str, str, str]] = [
    ("+", "Kado Cory Script Fix (1A Companion)", "Cory - Dog Companion"),
    ("+", "Kado Flora Fauna Anim Fix (Syanide)", "Flora and Fauna Soggy Muffin Patch"),
    ("-", "Kado Safebox Compass Fix", "Safebox's Compass"),
    ("+", "Kado Andromeda Fast Travel Fix", "Andromedas Fast Travel"),
    ("+", "Kado CS FairKey Stub (Twin Lamps Camonna Tong)", "Casino Gambling - MWSE"),
    ("+", "Kado BoV Windy Banner Texture Fix", "BoV"),
    ("+", "Kado Clean Vivec Cottage Longboat Hide (FTG)", "Vivec Cottage"),
    ("+", "Kado Roaring Arena Crash Mitigations (GVEA)", "Roaring Arena - Crash Fix"),
    ("+", "Kado Bustling Vivec Palace Zealot Trim", "Bustling Vivec"),
    ("+", "Kado Arrille Trapdoor Flicker Fix", "SNDLS Idle Calm Patch"),
    ("+", "Kado FTG Velvet Hand Pants Agt Crash Fix", "FTG_Pants_VanillaBodyFix"),
    ("+", "Kado FTG Seyda Neen Extra Longboat Removal", "Kado FTG Velvet Hand Pants Agt Crash Fix"),
    ("+", "Kado Muffinwind Vedam Script Fix (Soggy Muffin)", "Muffinwind Rebaked"),
    ("+", "Kado Distant Land Static Texture Fixes", "Kado Muffinwind Vedam Script Fix (Soggy Muffin)"),
    ("+", "Kado Suran Fix Oran Wall Clean (White Suran)", "Suran Placement Fixes - White Suran Edition"),
    ("-", "Kado Suran Pearl Keep Hide Waterfalls", "Suran - The Pearl of the Ascadian Isles"),
    ("-", "Kado Suran Waterfalls Keep Hide Pearl Corners", "Kado Suran Pearl Keep Hide Waterfalls"),
    ("-", "Kado Suran Pearl Keep One Dock Waterfall", "Kado Suran Waterfalls Keep Hide Pearl Corners"),
    ("+", "Kado Desele Wall Fix (Atmospheric Delights White Suran PfP)", "Atmospheric Delights Patch - White Suran"),
    ("+", "Kado Ablutions Init + Permanent Calm Guard", "Vvardenfell Ablutions Storm Atronach Edit"),
    # Parent then patch (patch higher priority)
    ("+", "Kado Gildergreen Pathgrid Fix (Lucewind)", "Gildergreen of Balmora"),
    ("-", "Kado Gildergreen Pathgrid Fix (OLOB)", "Kado Gildergreen Pathgrid Fix (Lucewind)"),
    ("+", "Kado Caldera Helvi Chest Fix (Governors Manor)", "Caldera Governors Manor Redone"),
    ("+", "Kado Suran Stacked NPC Hide (VFW Expansion + Sload)", "Sload and Slavers Ruined Molag Mar Patch"),
    ("+", "Kado Narsis Chest Wares Fix (Magical Mainland Homes)", "Magical Mainland Homes"),
    ("-", "Kado Balmirak Land Fix (OLOB)", "Balmirak"),
    ("+", "Kado Galdalior TR ID Fix (Morrowind Crafting)", "Morrowind Crafting 3.1a Full (TR Edition)"),
    ("+", "Kado Moon Sugar Balmora Arrival Fix", "Moon Sugar Madness"),
    ("+", "Kado DRIP Price Multiplier", "DRIP - Dynamic Randomised Item Properties"),
    ("-", "Kado BB Pluginless Body Retarget (3.2 ESP)", "Better Bodies 3.0 Pluginless"),
    ("+", "Kado BC Pants Groin-Only (BodyPart CTD Fix)", "Better Clothes Bodypart Race Fix"),
    ("+", "Kado Post-Merge Clothing Graft Strip (BodyPart CTD Fix)", "Kado BC Pants Groin-Only (BodyPart CTD Fix)"),
    ("+", "Kado Better Robes Chest-Only (BodyPart CTD Fix)", "Better Robes - Updated Tamriel Rebuilt Patch"),
]

# Old name stems to strip from working (any line containing these as Kado old titles)
OLD_KADO_PREFIXES = (
    "Kado Cory Script Fix",
    "Kado Flora Fauna Anim Fix",
    "Kado Safebox Compass Fix",
    "Kado Andromeda Fast Travel Fix",
    "Kado CS FairKey Stub",
    "Kado BoV Banner Texture Fix",
    "Kado BoV Windy Banner Texture Fix",
    "Kado Clean Vivec Cottage Longboat Hide",
    "Kado Roaring Arena Crash Mitigations",
    "Kado Bustling Vivec Palace Zealot Trim",
    "Kado Arrille Trapdoor Flicker Fix",
    "Kado FTG Pants Agt Crash Fix",
    "Kado FTG Velvet Hand Pants Agt Crash Fix",
    "Kado FTG Seyda Longboat Removal",
    "Kado FTG Seyda Neen Extra Longboat Removal",
    "Kado Muffin Vedam Script Fix",
    "Kado Muffinwind Vedam Script Fix",
    "Kado DL Distant Static Texture Fixes",
    "Kado Distant Land Static Texture Fixes",
    "Kado Suran Fix Oran Wall Clean",
    "Kado Suran Pearl Keep Hide Waterfalls",
    "Kado Suran Waterfalls Keep Hide Pearl Corners",
    "Kado Suran Pearl Keep One Dock Waterfall",
    "Kado AD WS Desele Wall Fix",
    "Kado Atmospheric Delights White Suran Desele Wall Fix",
    "Kado Desele Wall Fix",
    "Kado Ablutions Hygiene Calm Fix",
    "Kado Ablutions Init + Permanent Calm Guard",
    "Kado Gildergreen Lucewind Pathgrid Fix",
    "Kado Gildergreen OLOB Pathgrid Fix",
    "Kado Gildergreen Pathgrid Fix",
    "Kado Caldera Helvi Chest Fix",
    "Kado Suran Sload Duplicate Hide",
    "Kado Suran Stacked NPC Hide",
    "Kado MMH Narsis Chest Wares Fix",
    "Kado Narsis Chest Wares Fix",
    "Kado Balmirak OLOB Land Fix",
    "Kado Balmirak Land Fix",
    "Kado MC Galdalior TR ID Fix",
    "Kado Galdalior TR ID Fix",
    "Kado Moon Sugar Balmora Arrival Fix",
)


def strip_prefix(line: str) -> str:
    s = line.strip()
    if s.startswith("+") or s.startswith("-"):
        return s[1:]
    return s


def is_old_kado_line(name: str) -> bool:
    if not name.startswith("Kado"):
        return False
    # Remove ALL Kado lines that match our known set / new names so we re-insert cleanly
    for p in OLD_KADO_PREFIXES:
        if name == p or name.startswith(p + " ") or name.startswith(p + "(") or name.startswith(p + " ("):
            return True
    # Also any exact new placement name
    for _, kado, _ in PLACEMENTS:
        if name == kado:
            return True
    return name.startswith("Kado ") and any(
        x in name
        for x in (
            "Fix",
            "Stub",
            "Hide",
            "Trim",
            "Removal",
            "Mitigations",
            "Guard",
            "Wall Clean",
            "Texture Fixes",
            "Waterfall",
        )
    )


def find_anchor_index(names: list[str], anchor: str) -> int:
    for i, n in enumerate(names):
        if n == anchor or n.startswith(anchor):
            return i
    raise KeyError(f"Anchor not found: {anchor!r}")


def rebuild_working() -> list[str]:
    raw = WORKING.read_text(encoding="utf-8").splitlines()
    # Keep non-kado-our-patch lines; track headers/comments
    kept: list[str] = []
    for line in raw:
        if not line.strip():
            kept.append(line)
            continue
        if line.startswith("#"):
            kept.append(line)
            continue
        name = strip_prefix(line)
        if is_old_kado_line(name):
            continue
        kept.append(line)

    # Insert placements sequentially so chain anchors work
    for flag, kado, anchor in PLACEMENTS:
        names = [strip_prefix(l) for l in kept if l.strip() and not l.startswith("#") and (l.startswith("+") or l.startswith("-"))]
        # Build index into kept for mod lines only is hard; operate on kept mod entries
        # Re-find anchor in kept
        idx = None
        for i, line in enumerate(kept):
            if not (line.startswith("+") or line.startswith("-")):
                continue
            if strip_prefix(line) == anchor or strip_prefix(line).startswith(anchor):
                idx = i
                break
        if idx is None:
            raise KeyError(f"Anchor not in working after strip: {anchor!r} (for {kado})")
        # Skip if already immediately present
        entry = f"{flag}{kado}"
        # Remove any accidental duplicate of this kado first
        kept = [l for l in kept if not ((l.startswith("+") or l.startswith("-")) and strip_prefix(l) == kado)]
        # re-find idx after purge
        idx = None
        for i, line in enumerate(kept):
            if not (line.startswith("+") or line.startswith("-")):
                continue
            if strip_prefix(line) == anchor or strip_prefix(line).startswith(anchor):
                idx = i
                break
        kept.insert(idx + 1, entry)

    return kept


def rebuild_profile(working_lines: list[str]) -> list[str]:
    """Reverse working mods; preserve non-mod header/DLC from profile."""
    profile_raw = PROFILE.read_text(encoding="utf-8").splitlines()
    header = []
    trailer = []
    # Collect enable flags for ALL mods currently in profile (by name)
    flags: dict[str, str] = {}
    for line in profile_raw:
        if line.startswith("+") or line.startswith("-"):
            flags[strip_prefix(line)] = line[0]

    # Working mod entries in display order
    working_mods = []
    for line in working_lines:
        if line.startswith("+") or line.startswith("-"):
            name = strip_prefix(line)
            # Prefer working flag; for renames use working which we set correctly
            working_mods.append(line[0] + name)

    # Reverse for MO2
    reversed_mods = list(reversed(working_mods))

    out = ["# This file was automatically generated by Mod Organizer."]
    out.extend(reversed_mods)
    out.append("*DLC: Bloodmoon")
    out.append("*DLC: Tribunal")
    return out


def main() -> int:
    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    shutil.copy2(WORKING, WORKING.with_suffix(f".txt.bak_kado_place_{stamp}"))
    shutil.copy2(PROFILE, PROFILE.with_name(f"modlist.txt.bak_kado_place_{stamp}"))

    working = rebuild_working()
    # Ensure CRLF
    WORKING.write_text("\n".join(working) + "\n", encoding="utf-8", newline="\n")
    # normalize to CRLF for MO2 comfort on working too
    text = WORKING.read_text(encoding="utf-8")
    WORKING.write_bytes(text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))

    profile = rebuild_profile(working)
    PROFILE.write_bytes(("\r\n".join(profile) + "\r\n").encode("utf-8"))

    # Report
    kados_w = [l for l in working if "Kado" in l and (l.startswith("+") or l.startswith("-"))]
    print(f"Working Kado entries: {len(kados_w)}")
    for l in kados_w:
        print(f"  {l}")

    # Verify each is after its parent
    names = [strip_prefix(l) for l in working if l.startswith("+") or l.startswith("-")]
    print("\nPlacement checks:")
    for flag, kado, anchor in PLACEMENTS:
        try:
            ia = next(i for i, n in enumerate(names) if n == anchor or n.startswith(anchor))
            ik = names.index(kado)
            ok = ik > ia
            print(f"  {'OK' if ok else 'BAD'} {kado!r} after {anchor!r} (idx {ik} vs {ia})")
        except Exception as e:
            print(f"  ERR {kado}: {e}")

    print(f"\nBackups: bak_kado_place_{stamp}")
    print(f"Profile written: {PROFILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
