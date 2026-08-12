#!/usr/bin/env python3
"""Sync MO2 profile Morrowind.ini [Game Files] from loadorder.txt.

MO2's right pane and the game read GameFile* from Morrowind.ini, NOT loadorder.txt.
Restore backup only rewrites loadorder.txt; ini stays stale until MO2 syncs (often never
while a session is open). Run this with MO2 fully closed.

Usage:
  python tools/sync_morrowind_ini_from_loadorder.py
  python tools/sync_morrowind_ini_from_loadorder.py --source loadorder.txt.2026_07_03_10_49_58
"""
from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
DEFAULT_SOURCE = PROFILE / "loadorder.txt"
INI_PATH = PROFILE / "Morrowind.ini"
GAME_FILES_HEADER = "[Game Files]"


def load_plugins(path: Path) -> list[str]:
    out: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        out.append(line)
    return out


def read_ini_sections(text: str) -> tuple[str, str]:
    """Return (before [Game Files] inclusive header line, after last GameFile line)."""
    lines = text.splitlines(keepends=True)
    start = None
    for i, line in enumerate(lines):
        if line.rstrip("\r\n") == GAME_FILES_HEADER:
            start = i
            break
    if start is None:
        raise ValueError(f"{INI_PATH}: missing {GAME_FILES_HEADER} section")

    end = start + 1
    while end < len(lines):
        stripped = lines[end].strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            break
        if stripped.startswith("GameFile") and "=" in stripped and not stripped.startswith(";GameFile"):
            end += 1
            continue
        if stripped.startswith(";GameFile"):
            end += 1
            continue
        if stripped == "":
            end += 1
            continue
        break

    before = "".join(lines[: start + 1])
    if not before.endswith("\n"):
        before += "\n"
    after = "".join(lines[end:])
    return before, after


def write_game_files_section(plugins: list[str]) -> str:
    return "".join(f"GameFile{i}={name}\n" for i, name in enumerate(plugins))


def sync(source: Path, dry_run: bool = False) -> None:
    if not source.exists():
        raise FileNotFoundError(source)
    if not INI_PATH.exists():
        raise FileNotFoundError(INI_PATH)

    plugins = load_plugins(source)
    ini_text = INI_PATH.read_text(encoding="utf-8", errors="replace")
    before, after = read_ini_sections(ini_text)
    new_body = write_game_files_section(plugins)
    new_ini = before + new_body + after

    active_before = sum(
        1
        for line in ini_text.splitlines()
        if line.startswith("GameFile") and "=" in line and not line.startswith(";GameFile")
    )

    print(f"Source: {source.name} ({len(plugins)} plugins)")
    print(f"Morrowind.ini active GameFile before: {active_before}")
    print(f"Morrowind.ini active GameFile after:  {len(plugins)}")

    if dry_run:
        print("Dry run — no files written.")
        return

    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    backup = INI_PATH.with_suffix(f".ini.bak_sync_{stamp}")
    shutil.copy2(INI_PATH, backup)
    INI_PATH.write_text(new_ini, encoding="utf-8", newline="\n")
    print(f"Backed up ini -> {backup.name}")
    print(f"Wrote {INI_PATH.name} [Game Files] from {source.name}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help="loadorder.txt or dated backup (default: live loadorder.txt)",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    source = args.source
    if not source.is_absolute():
        candidate = PROFILE / source
        if candidate.exists():
            source = candidate

    try:
        sync(source, dry_run=args.dry_run)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
