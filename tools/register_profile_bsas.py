#!/usr/bin/env python3
"""Register BSAs in profile Morrowind.ini [Archives] section.

Scans MO2 Mods folder for .bsa files, keeps vanilla game BSAs first, then mod BSAs
whose matching .esm/.esp is enabled in loadorder.txt.

Tamriel_Data and OAAB_Data are loose-file installs in this setup — no .bsa on disk.

Requires MO2 fully closed. Creates Morrowind.ini.bak_bsa_{stamp} before writing.

Usage:
    python tools/register_profile_bsas.py
    python tools/register_profile_bsas.py --profile "C:\\Users\\kado\\AppData\\Local\\ModOrganizer\\Morrowind\\profiles\\Kado"
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

DEFAULT_PROFILE = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado"
)
DEFAULT_MODS = Path(r"C:\Games\Morrowind mods\Mods")
DEFAULT_GAME_DATA = Path(r"C:\Games\Steam\steamapps\common\Morrowind\Data Files")

VANILLA_BSA_ORDER = ("Morrowind.bsa", "Tribunal.bsa", "Bloodmoon.bsa")


def mo2_running() -> bool:
    try:
        out = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq ModOrganizer.exe"],
            capture_output=True,
            text=True,
            check=False,
        )
        return "ModOrganizer.exe" in out.stdout
    except OSError:
        return False


def read_enabled_plugins(loadorder_path: Path) -> set[str]:
    enabled: set[str] = set()
    for line in loadorder_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("*"):
            continue
        enabled.add(line.lower())
    return enabled


def find_mod_bsas(mods_dir: Path) -> dict[str, Path]:
    """Map lowercase bsa basename -> absolute path (first found)."""
    found: dict[str, Path] = {}
    if not mods_dir.is_dir():
        return found
    for bsa in mods_dir.rglob("*.bsa"):
        key = bsa.name.lower()
        found.setdefault(key, bsa)
    return found


def bsa_plugin_stem(bsa_name: str) -> str:
    """MW_Children_1_0.bsa -> mw_children_1_0.esm (common pattern)."""
    stem = Path(bsa_name).stem.lower()
    return stem


def select_mod_archives(
    mod_bsas: dict[str, Path], enabled_plugins: set[str]
) -> list[str]:
    selected: list[str] = []
    for bsa_key in sorted(mod_bsas):
        path = mod_bsas[bsa_key]
        stem = bsa_plugin_stem(path.name)
        candidates = {f"{stem}.esm", f"{stem}.esp", f"{stem}.esl"}
        if candidates & enabled_plugins:
            selected.append(path.name)  # preserve on-disk casing
    return selected


def parse_ini_sections(text: str) -> tuple[list[str], dict[str, list[str]]]:
    lines = text.splitlines(keepends=True)
    order: list[str] = []
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in lines:
        m = re.match(r"^\[([^\]]+)\]\s*$", line.strip())
        if m:
            current = m.group(1)
            if current not in sections:
                sections[current] = []
                order.append(current)
            sections[current].append(line)
        elif current is not None:
            sections[current].append(line)
    return order, sections


def rebuild_ini(
    original: str,
    section_order: list[str],
    sections: dict[str, list[str]],
) -> str:
    parts: list[str] = []
    for name in section_order:
        parts.extend(sections[name])
    # Preserve trailing content outside known sections (shouldn't happen)
    return "".join(parts)


def replace_archives_section(
    ini_text: str, archive_names: list[str]
) -> str:
    section_order, sections = parse_ini_sections(ini_text)
    if "Archives" not in sections:
        raise ValueError("[Archives] section not found in Morrowind.ini")

    new_lines = ["[Archives]\n"]
    for i, name in enumerate(archive_names):
        new_lines.append(f"Archive {i}={name}\n")

    sections["Archives"] = new_lines
    return rebuild_ini(ini_text, section_order, sections)


def main() -> int:
    parser = argparse.ArgumentParser(description="Register BSAs in profile Morrowind.ini")
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    parser.add_argument("--mods", type=Path, default=DEFAULT_MODS)
    parser.add_argument("--game-data", type=Path, default=DEFAULT_GAME_DATA)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if mo2_running():
        print("ERROR: ModOrganizer.exe is running. Close MO2 completely first.", file=sys.stderr)
        return 1

    ini_path = args.profile / "Morrowind.ini"
    loadorder_path = args.profile / "loadorder.txt"
    if not ini_path.is_file():
        print(f"ERROR: Missing {ini_path}", file=sys.stderr)
        return 1
    if not loadorder_path.is_file():
        print(f"ERROR: Missing {loadorder_path}", file=sys.stderr)
        return 1

    enabled = read_enabled_plugins(loadorder_path)
    mod_bsas = find_mod_bsas(args.mods)
    mod_archive_names = select_mod_archives(mod_bsas, enabled)

    archives: list[str] = []
    for name in VANILLA_BSA_ORDER:
        if (args.game_data / name).is_file():
            archives.append(name)
        else:
            print(f"WARN: vanilla BSA not found in game Data Files: {name}", file=sys.stderr)

    archives.extend(mod_archive_names)

    print("Planned [Archives] registration:")
    for i, name in enumerate(archives):
        print(f"  Archive {i}={name}")

    if mod_bsas:
        print("\nAll .bsa files under Mods (for reference):")
        for name, path in sorted(mod_bsas.items()):
            flag = (
                "REGISTERED"
                if path.name in mod_archive_names
                else "skipped (no enabled plugin match)"
            )
            print(f"  {path.name} — {flag}")

    loose_note = []
    for esm in ("tamriel_data.esm", "oaab_data.esm"):
        if esm in enabled:
            loose_note.append(esm)
    if loose_note:
        print(
            "\nNote: enabled loose data masters (no .bsa in Mods — MO2 VFS serves loose files): "
            + ", ".join(loose_note)
        )

    ini_text = ini_path.read_text(encoding="utf-8", errors="replace")
    new_ini = replace_archives_section(ini_text, archives)

    if args.dry_run:
        print("\n--dry-run: no file written.")
        return 0

    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    backup = ini_path.with_name(f"Morrowind.ini.bak_bsa_{stamp}")
    backup.write_text(ini_text, encoding="utf-8", newline="\n")
    ini_path.write_text(new_ini, encoding="utf-8", newline="\n")
    print(f"\nBackup: {backup}")
    print(f"Updated: {ini_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
