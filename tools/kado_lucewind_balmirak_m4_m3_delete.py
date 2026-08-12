#!/usr/bin/env python3
"""Kado: DELE Lucewind crumbs in Balmora (-4,-3) (Balmirak west gash / bridge cell).

Deletes after Balmora Lucewind.ESP:
  FRMR mast=Morrowind idx=34121  com_basket_01_empty   (~ -24605, -16405)
  FRMR mast=Lucewind  idx=970    Terrain_rocks_WG_04   (~ -24790, -17040)

Both sit on the NE seam of (-4,-3); Balmirak owns bridges/foliage further west.

Run: python tools/kado_lucewind_balmirak_m4_m3_delete.py
Load after: Balmora Lucewind.ESP (alongside GG Well Platform Delete is fine).
"""
from __future__ import annotations

import struct
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"

LUCE = MODS / "Lucewind - Balmora" / "Balmora Lucewind.ESP"
OUT_DIR = MODS / "Kado Lucewind Balmirak (-4_-3) Delete"
OUT_ESP = "Kado Lucewind Balmirak (-4_-3) Delete.ESP"

MASTERS = [
    ("Morrowind.esm", DATA / "Morrowind.esm"),
    ("Tribunal.esm", DATA / "Tribunal.esm"),
    ("Bloodmoon.esm", DATA / "Bloodmoon.esm"),
    ("Balmora Lucewind.ESP", LUCE),
]
MW_MAST_IDX = 1
LUCEWIND_MAST_IDX = 4

# (mast_idx_in_this_esp, obj_idx, NAME bytes)
DELETES = [
    (MW_MAST_IDX, 34121, b"com_basket_01_empty\x00"),
    (LUCEWIND_MAST_IDX, 970, b"Terrain_rocks_WG_04\x00"),
]

CELL_NAME = b"Balmora\x00"
# Match vanilla/Lucewind (-4,-3): Illegal_To_Sleep only
CELL_DATA = struct.pack("<Iii", 0x0002, -4, -3)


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
        "DELE Lucewind com_basket_01_empty (MW 34121) + Terrain_rocks_WG_04 "
        "(local 970) in Balmora (-4,-3) NE seam - Balmirak west gash."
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
    for mast_idx, obj_idx, name in DELETES:
        body += sub(b"FRMR", pack_frmr(mast_idx, obj_idx))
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
        "Kado Lucewind Balmirak (-4_-3) Delete\n"
        "======================================\n\n"
        "Deletes Lucewind edits in Balmora (-4,-3) NE seam:\n"
        "  com_basket_01_empty   (Morrowind FRMR 34121)\n"
        "  Terrain_rocks_WG_04  (Lucewind local FRMR 970)\n\n"
        "Balmirak bridges/foliage further west (~X -27700) untouched.\n\n"
        "Left panel: below Lucewind - Balmora (next to GG Well Delete).\n"
        "Right panel: after Balmora Lucewind.ESP.\n\n"
        "Note: underscore in (-4_-3) avoids Wrye Mash exclusion-group commas.\n\n"
        "Regenerate: python tools/kado_lucewind_balmirak_m4_m3_delete.py\n",
        encoding="utf-8",
    )

    meta = OUT_DIR / "meta.ini"
    if not meta.is_file():
        meta.write_text(
            "[General]\ngameName=Morrowind\nmodid=0\nversion=\nnewestVersion=\n"
            "category=0\nnexusFileStatus=1\ninstallationFile=\n"
            "repository=Nexus\nignoredVersion=\ncomments=\nnotes=\n"
            "nexusDescription=\nurl=\nhasCustomURL=false\nlastNexusQuery=\n"
            "lastNexusUpdate=\nnexusLastModified=\nconverted=false\n"
            "validated=false\ncolor=@Variant(\\0\\0\\0\\x43\\0\\xff\\xff\\0\\0\\0\\0\\0\\0\\0\\0)\n"
            "tracked=0\n\n[installedFiles]\nsize=0\n",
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
