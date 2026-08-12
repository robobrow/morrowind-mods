#!/usr/bin/env python3
"""Remove Kado Cory Script Fix.ESP from load order (MWSE-only fix)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
LIVE = PROFILE / "loadorder.txt"
PATCH_ESP = "Kado Cory Script Fix.ESP"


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
    if PATCH_ESP not in plugins:
        print(f"{PATCH_ESP} not in load order — OK (MWSE-only fix)")
        return 0
    plugins.remove(PATCH_ESP)
    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    backup = PROFILE / f"loadorder.txt.{stamp}"
    backup.write_text(LIVE.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
    out_path = PROFILE / f"loadorder.txt.{stamp}_cory_mwse_only"
    out_path.write_text("\n".join(plugins) + "\n", encoding="utf-8")
    print(f"Removed {PATCH_ESP} from load order ({len(plugins)} plugins)")
    print(f"Apply: python tools/apply_profile_loadorder.py --source {out_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
