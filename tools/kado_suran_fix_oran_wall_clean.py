#!/usr/bin/env python3
"""Clean Suran Fix - White Suran Version.ESP Oran Manor DELE FRMR.

Stock Suran Fix deletes MastIdx:1 ObjIdx:874997 (invalid) for in_hlaalu_wall.
Vanilla Oran wall is ObjIdx:262370. Wrong index â†’ Warnings.txt orphan;
correct white wall still placed â†’ possible double wall.

Output: VFS override with same filename (left panel below Suran Placement Fixes).
"""
from __future__ import annotations

import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
TES3CMD = ROOT / "tes3cmd.exe"
SOURCE = Path(
    r"C:\Games\Morrowind mods\Mods\Suran Placement Fixes - White Suran Edition"
    r"\Suran Fix - White Suran Version.ESP"
)
OUT_DIR = Path(r"C:\Games\Morrowind mods\Mods\Kado Suran Fix Oran Wall Clean (White Suran)")
OUT_ESP = "Suran Fix - White Suran Version.ESP"

OLD_FRMR = struct.pack("<I", (1 << 24) | 874997)
NEW_FRMR = struct.pack("<I", (1 << 24) | 262370)


def main() -> int:
    if not SOURCE.is_file():
        print(f"Missing {SOURCE}")
        return 1

    data = bytearray(SOURCE.read_bytes())
    count = data.count(OLD_FRMR)
    if count != 1:
        print(f"Expected exactly 1 bad FRMR, found {count}")
        return 1
    idx = data.find(OLD_FRMR)
    data[idx : idx + 4] = NEW_FRMR

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / OUT_ESP
    out_path.write_bytes(data)

    (OUT_DIR / "README.txt").write_text(
        "Kado Suran Fix Oran Wall Clean\n"
        "==============================\n\n"
        "VFS override of Suran Fix - White Suran Version.ESP\n"
        "Left panel: below Suran Placement Fixes - White Suran Edition.\n\n"
        "Fixes Oran Manor DELE: ObjIdx 874997 -> 262370 (vanilla in_hlaalu_wall).\n"
        "Silences Warnings.txt orphan; removes possible double wall.\n\n"
        "Regenerate: python tools/kado_suran_fix_oran_wall_clean.py\n",
        encoding="utf-8",
    )

    r = subprocess.run(
        [str(TES3CMD), "dump", "--exact-id", "Suran, Oran Manor", str(out_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    print(r.stdout)
    if "ObjIdx:262370" not in (r.stdout or ""):
        print("WARN: expected ObjIdx:262370 in dump", file=sys.stderr)
        return 1
    if "874997" in (r.stdout or ""):
        print("WARN: old ObjIdx still present", file=sys.stderr)
        return 1

    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
