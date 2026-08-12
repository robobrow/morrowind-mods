#!/usr/bin/env python3
"""Kado: clean replacement for Atmospheric Delights White Suran PfP wall patch.

Broken ESP: FRMR MastIdx:4 ObjIdx:159 named luce_ws_in_hlaalu_wall (local STAT).
PfP Desele wall is MW ref MastIdx:1 ObjIdx:262862 (in_hlaalu_wall) at same XYZ.

This plugin defines the STAT, DELETes that MW wall, places a local white-wall ref.
"""
from __future__ import annotations

import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
TES3CMD = ROOT / "tes3cmd.exe"
BROKEN = Path(
    r"C:\Games\Morrowind mods\Mods\Atmospheric Delights Patch - White Suran"
    r"\Atmospheric Delights - White Suran - PfP Patch.ESP"
)
OUT_DIR = Path(r"C:\Games\Morrowind mods\Mods\Kado Desele Wall Fix (Atmospheric Delights White Suran PfP)")
PATCH_ESP = "Kado Desele Wall Fix.ESP"
MASTERS = [
    (Path(r"C:\Games\Steam\steamapps\common\Morrowind\Data Files\Morrowind.esm"), "Morrowind.esm"),
    (Path(r"C:\Games\Morrowind mods\Mods\Patch for Purists\Patch for Purists.esm"), "Patch for Purists.esm"),
]

DELE_MAST = 1
DELE_OBJ = 262862
WALL_ID = b"luce_ws_in_hlaalu_wall\x00"
# Ref DATA from broken patch (pos + angles)
WALL_DATA = bytes.fromhex("010086c3008022c40000fe420000000000000000db0fc93f")
# Cell DATA from broken patch (flags / fog)
CELL_DATA = bytes.fromhex("050000002d1721000000803f")
CELL_NAME = b"Suran, Desele's House of Earthly Delights\x00"


def sub(name: bytes, payload: bytes) -> bytes:
    return name + struct.pack("<I", len(payload)) + payload


def build_hedr(author: str, description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += author.encode("latin-1")[:31].ljust(32, b"\x00")
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR payload size {len(payload)} != 300")
    return b"HEDR" + struct.pack("<I", 300) + payload


def build_header(masters: list[tuple[Path, str]], n_records: int) -> bytes:
    out = build_hedr(
        "Kado",
        "Desele WS wall: local FRMR + DELE PfP MW wall (replaces dirty AD WS PfP patch).",
        n_records,
    )
    for path, name in masters:
        mb = name.encode("latin-1") + b"\x00"
        size = path.stat().st_size if path.is_file() else 0
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack("<Q", size)
    return out


def pack_frmr(mast_idx: int, obj_idx: int) -> bytes:
    return struct.pack("<I", ((mast_idx & 0xFF) << 24) | (obj_idx & 0xFFFFFF))


def extract_stat() -> bytes:
    data = BROKEN.read_bytes()
    hdr_size = struct.unpack_from("<I", data, 4)[0]
    pos = 16 + hdr_size
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rlen = struct.unpack_from("<I", data, pos + 4)[0]
        if rtype == b"STAT":
            return data[pos : pos + 16 + rlen]
        pos += 16 + rlen
    raise RuntimeError("STAT not found in broken patch")


def build_cell() -> bytes:
    body = b""
    body += sub(b"NAME", CELL_NAME)
    body += sub(b"DATA", CELL_DATA)
    body += sub(b"NAM0", struct.pack("<I", 2))
    # Delete PfP's MW wall at that spot
    body += sub(b"FRMR", pack_frmr(DELE_MAST, DELE_OBJ))
    body += sub(b"NAME", b"in_hlaalu_wall\x00")
    body += sub(b"DELE", struct.pack("<I", 0))
    # Local White Suran wall
    body += sub(b"FRMR", pack_frmr(0, 1))
    body += sub(b"NAME", WALL_ID)
    body += sub(b"DATA", WALL_DATA)
    return b"CELL" + struct.pack("<I", len(body)) + struct.pack("<II", 0, 0) + body


def main() -> int:
    if not BROKEN.is_file():
        print(f"Missing {BROKEN}")
        return 1

    stat = extract_stat()
    cell = build_cell()
    header = build_header(MASTERS, n_records=2)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / PATCH_ESP
    with out_path.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<I", 0))
        f.write(struct.pack("<I", 0))
        f.write(header)
        f.write(stat)
        f.write(cell)

    (OUT_DIR / "README.txt").write_text(
        "Kado Desele Wall Fix (Atmospheric Delights White Suran PfP)\n"
        "==========================\n\n"
        "Replaces: Atmospheric Delights - White Suran - PfP Patch.ESP\n"
        "DISABLE that mod. Keep White Suran (provides bw\\bw_Hlaalu_Wall.nif).\n\n"
        "Load after Atmospheric Delights.ESP (and PfP).\n\n"
        "Regenerate: python tools/kado_ad_ws_desele_wall_fix.py\n",
        encoding="utf-8",
    )

    r = subprocess.run(
        [str(TES3CMD), "dump", "--head", str(out_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    print(r.stdout or r.stderr)
    if "Version:1.3" not in (r.stdout or ""):
        print("WARN: unexpected header dump", file=sys.stderr)

    r2 = subprocess.run(
        [str(TES3CMD), "dump", str(out_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    print(r2.stdout)
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
