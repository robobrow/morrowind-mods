#!/usr/bin/env python3
"""Gildergreen of Balmora — tree + platform only (no plaza clutter / no PGRD).

Keeps:
  flora_tree_gl_06
  in_velothi_platform_01

Drops: benches, shrine, Heddvild, loot, lanterns, ashpit, and the vanilla-based
PGRD (so Balmora Lucewind pathgrid wins without a separate restore patch).

Run: python tools/kado_gildergreen_tree_only.py
"""
from __future__ import annotations

import struct
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"

SRC = MODS / "Gildergreen of Balmora" / "GildergreenOfBalmora.esp"
OUT_DIR = MODS / "Kado Gildergreen Tree Only"
OUT_ESP = "Kado Gildergreen Tree Only.ESP"

KEEP_NAMES = {b"flora_tree_gl_06", b"in_velothi_platform_01"}
MASTERS = ["Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm"]


def pack_sub(stype: bytes, payload: bytes) -> bytes:
    return stype + struct.pack("<I", len(payload)) + payload


def build_hedr(description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += b"Kado" + b"\x00" * 28
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR payload size {len(payload)} != 300")
    return b"HEDR" + struct.pack("<I", 300) + payload


def resolve_master_path(name: str) -> Path:
    if name in ("Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm"):
        p = DATA / name
        if p.is_file():
            return p
    hit = next(MODS.rglob(name), None)
    if hit and hit.is_file():
        return hit
    raise FileNotFoundError(name)


def build_header(masters: list[str], n_records: int, description: str) -> bytes:
    out = build_hedr(description, n_records)
    for name in masters:
        mb = name.encode("latin-1") + b"\x00"
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack(
            "<Q", resolve_master_path(name).stat().st_size
        )
    return out


def iter_subs(body: bytes):
    pos = 0
    while pos + 8 <= len(body):
        st = body[pos : pos + 4]
        sz = struct.unpack_from("<I", body, pos + 4)[0]
        payload = body[pos + 8 : pos + 8 + sz]
        yield st, payload
        pos += 8 + sz


def extract_cell_body(esp: Path) -> bytes:
    data = esp.read_bytes()
    hdr_size = struct.unpack_from("<I", data, 4)[0]
    pos = 16 + hdr_size
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rsize = struct.unpack_from("<I", data, pos + 4)[0]
        if rtype == b"CELL":
            return data[pos + 16 : pos + 16 + rsize]
        pos += 16 + rsize
    raise RuntimeError("CELL not found in Gildergreen ESP")


def trim_cell(body: bytes) -> bytes:
    """Keep cell header subs until first FRMR; then only KEEP_NAMES ref groups."""
    header = bytearray()
    kept_groups: list[bytes] = []
    cur: list[tuple[bytes, bytes]] | None = None
    cur_name: bytes | None = None

    def flush():
        nonlocal cur, cur_name
        if cur is None:
            return
        if cur_name in KEEP_NAMES:
            blob = b"".join(pack_sub(st, pl) for st, pl in cur)
            kept_groups.append(blob)
        cur = None
        cur_name = None

    seen_frmr = False
    for st, payload in iter_subs(body):
        if st == b"FRMR":
            flush()
            seen_frmr = True
            cur = [(st, payload)]
            cur_name = None
            continue
        if not seen_frmr:
            header.extend(pack_sub(st, payload))
            continue
        assert cur is not None
        cur.append((st, payload))
        if st == b"NAME" and cur_name is None:
            cur_name = payload.split(b"\x00", 1)[0]
    flush()

    if len(kept_groups) != len(KEEP_NAMES):
        raise RuntimeError(
            f"expected {len(KEEP_NAMES)} kept refs, got {len(kept_groups)}"
        )

    # Rewrite NAM0 if present in header
    new_header = bytearray()
    for st, payload in iter_subs(bytes(header)):
        if st == b"NAM0":
            new_header.extend(pack_sub(b"NAM0", struct.pack("<I", len(kept_groups))))
        else:
            new_header.extend(pack_sub(st, payload))
    if b"NAM0" not in bytes(header):
        # after DATA is typical; append
        new_header.extend(pack_sub(b"NAM0", struct.pack("<I", len(kept_groups))))

    body_out = bytes(new_header) + b"".join(kept_groups)
    return b"CELL" + struct.pack("<I", len(body_out)) + struct.pack("<II", 0, 0) + body_out


def main() -> int:
    if not SRC.is_file():
        raise SystemExit(f"missing {SRC}")
    cell = trim_cell(extract_cell_body(SRC))
    desc = "Gildergreen tree+platform only; no plaza/PGRD (Lucewind pathgrid)."
    header = build_header(MASTERS, 1, desc)
    tes3 = b"TES3" + struct.pack("<I", len(header)) + struct.pack("<II", 0, 0) + header
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / OUT_ESP
    out_path.write_bytes(tes3 + cell)
    (OUT_DIR / "README.txt").write_text(
        "Kado Gildergreen Tree Only\n"
        "Replaces GildergreenOfBalmora.esp for Lucewind builds.\n"
        "Keeps flora_tree_gl_06 + in_velothi_platform_01 only.\n"
        "Disable Gildergreen of Balmora and the Lucewind/OLOB pathgrid fixes.\n"
        f"Regenerate: python tools/kado_gildergreen_tree_only.py\n",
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
