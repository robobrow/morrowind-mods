#!/usr/bin/env python3
"""Insert Kado Arrille trapdoor patch ESP after Damp Little Squat in load order."""
from __future__ import annotations

import re
import sys
from datetime import datetime
from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
LIVE = PROFILE / "loadorder.txt"
PATCH_ESP = "Kado Arrille Trapdoor Flicker Fix.ESP"
ANCHOR = "Seyda Neen - Damp Little Squat.ESP"


def load_plugins(path: Path) -> list[str]:
    out: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def main() -> int:
    if not LIVE.is_file():
        print(f"Missing {LIVE}")
        return 1
    plugins = load_plugins(LIVE)
    if PATCH_ESP in plugins:
        print(f"{PATCH_ESP} already in load order at #{plugins.index(PATCH_ESP) + 1}")
        return 0
    try:
        idx = plugins.index(ANCHOR)
    except ValueError:
        print(f"Anchor {ANCHOR} not found in load order")
        return 1
    plugins.insert(idx + 1, PATCH_ESP)
    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    backup = PROFILE / f"loadorder.txt.{stamp}"
    backup.write_text(LIVE.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
    out_path = PROFILE / f"loadorder.txt.{stamp}_seyda_stability"
    out_path.write_text("\n".join(plugins) + "\n", encoding="utf-8")
    print(f"Wrote {out_path.name} ({len(plugins)} plugins)")
    print(f"Backup: {backup.name}")
    print(f"Inserted {PATCH_ESP} after {ANCHOR} (#{idx + 2})")
    print(f"Apply: python tools/apply_profile_loadorder.py --source {out_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
