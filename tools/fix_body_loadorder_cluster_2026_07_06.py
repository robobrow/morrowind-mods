#!/usr/bin/env python3
"""Fix body plugin cluster + remove tail duplicates; sync Morrowind.ini."""
from __future__ import annotations

import shutil
import sys
from datetime import datetime
from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
LOADORDER = PROFILE / "loadorder.txt"
INI = PROFILE / "Morrowind.ini"
STAMP = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")

BODY_CLUSTER = [
    "Better Bodies.esp",
    "BetterTRBodies.ESP",
    "Better Morag Tong Armor.ESP",
    "Better Clothes Complete.ESP",
    "Better Clothes Complete - Bodypart Race Fix.ESP",
    "Better Robes.ESP",
    "Better Robes TR.esp",
    "Mage Robes.ESP",
    "ESO Shimmerene Soiree.ESP",
]
TAIL_DUPES = {"Better Robes.ESP", "Better Robes TR.esp"}
ANCHOR_BEFORE = "Divine Dreugh Redux.ESP"


def backup(p: Path) -> None:
    shutil.copy2(p, p.with_suffix(p.suffix + f".{STAMP}_before_body_lo"))


def load_plugins() -> list[str]:
    out: list[str] = []
    for line in LOADORDER.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            out.append(s)
    return out


def fix(plugins: list[str]) -> list[str]:
    rest = [p for p in plugins if p not in BODY_CLUSTER and p not in TAIL_DUPES]

    if ANCHOR_BEFORE not in rest:
        raise SystemExit(f"missing anchor: {ANCHOR_BEFORE}")

    idx = rest.index(ANCHOR_BEFORE)
    return rest[:idx] + BODY_CLUSTER + rest[idx:]


def sync_ini(plugins: list[str]) -> None:
    text = INI.read_text(encoding="utf-8", errors="replace")
    header = "[Game Files]"
    if header not in text:
        raise SystemExit("no [Game Files]")
    before, _, after = text.partition(header)
    after_lines = after.splitlines(keepends=True)
    end = 0
    while end < len(after_lines):
        s = after_lines[end].strip()
        if s.startswith("[") and s.endswith("]"):
            break
        if s.startswith("GameFile") or s == "":
            end += 1
            continue
        break
    INI.write_text(
        before + header + "\n" + "".join(f"GameFile{i}={n}\n" for i, n in enumerate(plugins)) + "".join(after_lines[end:]),
        encoding="utf-8",
    )


def main() -> int:
    for p in (LOADORDER, INI):
        if not p.exists():
            print(f"missing {p}", file=sys.stderr)
            return 1
        backup(p)

    plugins = fix(load_plugins())
    LOADORDER.write_text("\n".join(plugins) + "\n", encoding="utf-8")
    sync_ini(plugins)
    print(f"loadorder: body cluster at Better Bodies..Mage Robes (+Shimmerene)")
    print(f"removed tail dupes: {sorted(TAIL_DUPES)}")
    print(f"synced {len(plugins)} GameFile entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
