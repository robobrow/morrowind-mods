#!/usr/bin/env python3
"""Kado: DELE Lucewind Gildergreen-area well + Hlaalu platform.

Deletes from Balmora (-3,-2) after Balmora Lucewind.ESP:
  FRMR 426  _ex_hlaalu_well           (~ -23598, -15829, 564)
  FRMR 431  In_Hlaalu_Platform_01     (~ -23595, -15830, 516)

Does not touch Kado Gildergreen Tree Only (flora_tree_gl_06 + in_velothi_platform_01).

Run: python tools/kado_lucewind_gg_well_platform_delete.py
Load after: Balmora Lucewind.ESP (before Merchants is fine; DELE persists).
"""
from __future__ import annotations

import struct
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"

LUCE = MODS / "Lucewind - Balmora" / "Balmora Lucewind.ESP"
OUT_DIR = MODS / "Kado Lucewind GG Well Platform Delete"
OUT_ESP = "Kado Lucewind GG Well Platform Delete.ESP"

# Lucewind-local refs (mast=0 inside Balmora Lucewind.ESP)
DELETES = [
    (426, b"_ex_hlaalu_well\x00"),
    (431, b"In_Hlaalu_Platform_01\x00"),
]

# Masters: MW/TB/BM + Lucewind. Lucewind = MastIdx 4 for FRMR DELE.
MASTERS = [
    ("Morrowind.esm", DATA / "Morrowind.esm"),
    ("Tribunal.esm", DATA / "Tribunal.esm"),
    ("Bloodmoon.esm", DATA / "Bloodmoon.esm"),
    ("Balmora Lucewind.ESP", LUCE),
]
LUCEWIND_MAST_IDX = 4

CELL_NAME = b"Balmora\x00"
CELL_DATA = struct.pack("<Iii", 0x0006, -3, -2)  # Has_Water | Illegal_To_Sleep


def sub(stype: bytes, payload: bytes) -> bytes:
    return stype + struct.pack("<I", len(payload)) + payload


def pack_frmr(mast_idx: int, obj_idx: int) -> bytes:
    return struct.pack("<I", ((mast_idx & 0xFF) << 24) | (obj_idx & 0xFFFFFF))


def build_hedr(description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += b"Kado" + b"\x00" * 28
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR payload size {len(payload)} != 300")
    return b"HEDR" + struct.pack("<I", 300) + payload


def build_header(n_records: int) -> bytes:
    desc = (
        "DELE Lucewind _ex_hlaalu_well + In_Hlaalu_Platform_01 near Gildergreen "
        "(-3,-2). Keep Tree Only tree/platform."
    )
    out = build_hedr(desc, n_records)
    for name, path in MASTERS:
        mb = name.encode("latin-1") + b"\x00"
        size = path.stat().st_size if path.is_file() else 0
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack("<Q", size)
    return out


def build_cell() -> bytes:
    body = b""
    body += sub(b"NAME", CELL_NAME)
    body += sub(b"DATA", CELL_DATA)
    body += sub(b"NAM0", struct.pack("<I", len(DELETES)))
    for obj_idx, name in DELETES:
        body += sub(b"FRMR", pack_frmr(LUCEWIND_MAST_IDX, obj_idx))
        body += sub(b"NAME", name)
        body += sub(b"DELE", struct.pack("<I", 0))
    return b"CELL" + struct.pack("<I", len(body)) + struct.pack("<II", 0, 0) + body


def main() -> int:
    if not LUCE.is_file():
        raise SystemExit(f"missing {LUCE}")
    for _, path in MASTERS:
        if not path.is_file():
            raise SystemExit(f"missing master {path}")

    header = build_header(1)
    tes3 = (
        b"TES3"
        + struct.pack("<I", len(header))
        + struct.pack("<II", 0, 0)
        + header
    )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / OUT_ESP
    out_path.write_bytes(tes3 + build_cell())

    (OUT_DIR / "README.txt").write_text(
        "Kado Lucewind GG Well Platform Delete\n"
        "=====================================\n\n"
        "Deletes Lucewind refs in Balmora (-3,-2):\n"
        "  _ex_hlaalu_well (FRMR 426)\n"
        "  In_Hlaalu_Platform_01 (FRMR 431)\n\n"
        "Does NOT remove Kado Gildergreen Tree Only "
        "(flora_tree_gl_06 + in_velothi_platform_01).\n\n"
        "Left panel: below Lucewind - Balmora.\n"
        "Right panel: after Balmora Lucewind.ESP.\n\n"
        "Regenerate: python tools/kado_lucewind_gg_well_platform_delete.py\n",
        encoding="utf-8",
    )

    r = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--head", str(out_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    print(r.stdout or r.stderr)
    r2 = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--type", "CELL", str(out_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    print(r2.stdout)
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
