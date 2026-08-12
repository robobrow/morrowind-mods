#!/usr/bin/env python3
"""Insert Kado Gildergreen OLOB Pathgrid Fix.ESP after GildergreenOfBalmora.esp."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
PLUGIN = "Kado Gildergreen OLOB Pathgrid Fix.ESP"
AFTER = "GildergreenOfBalmora.esp"


def main() -> None:
    src = PROFILE / "loadorder.txt"
    if not src.is_file():
        raise SystemExit(f"Missing {src}")
    lines = src.read_text(encoding="utf-8", errors="replace").splitlines()
    # strip empties at end but keep header
    plugins = [ln for ln in lines if ln.strip() and not ln.startswith("#")]
    header = [ln for ln in lines if ln.startswith("#")]
    if PLUGIN in plugins:
        print(f"Already present: {PLUGIN}")
        return
    if AFTER not in plugins:
        raise SystemExit(f"Missing anchor {AFTER}")
    idx = plugins.index(AFTER) + 1
    plugins.insert(idx, PLUGIN)
    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    out = PROFILE / f"loadorder.txt.{stamp}"
    body = "\n".join(header + plugins) + "\n"
    # CRLF for MO2
    out.write_bytes(body.replace("\n", "\r\n").encode("utf-8"))
    locked_src = PROFILE / "loadorder.txt"
    # copy paired lockedorder if exists for same live; also try latest backup pair
    live_locked = PROFILE / "lockedorder.txt"
    if live_locked.is_file():
        shutil.copy2(live_locked, PROFILE / f"lockedorder.txt.{stamp}")
    print(f"Wrote {out.name} (plugin after {AFTER} at index {idx})")
    print(f"Apply when MO2 closed:")
    print(f'  python tools/apply_profile_loadorder.py --source {out.name}')


if __name__ == "__main__":
    main()
