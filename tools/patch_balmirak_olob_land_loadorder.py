#!/usr/bin/env python3
"""Insert Kado Balmirak Land Fix (OLOB).ESP after Property in Town.esp."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
PLUGIN = "Kado Balmirak Land Fix (OLOB).ESP"
AFTER = "Property in Town.esp"


def main() -> None:
    src = PROFILE / "loadorder.txt"
    if not src.is_file():
        raise SystemExit(f"Missing {src}")
    lines = src.read_text(encoding="utf-8", errors="replace").splitlines()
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
    out.write_bytes(body.replace("\n", "\r\n").encode("utf-8"))
    live_locked = PROFILE / "lockedorder.txt"
    if live_locked.is_file():
        shutil.copy2(live_locked, PROFILE / f"lockedorder.txt.{stamp}")
    print(f"Wrote {out.name} (plugin after {AFTER} at index {idx})")
    print("Apply when MO2 closed:")
    print(f"  python tools/apply_profile_loadorder.py --source {out.name}")


if __name__ == "__main__":
    main()
