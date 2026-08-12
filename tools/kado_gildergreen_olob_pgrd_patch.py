#!/usr/bin/env python3
"""Restore OLOB Balmora (-3,-2) pathgrid after GildergreenOfBalmora.

Crash (MWSE.log 2026-07-14): Andromeda -> Balmora CTD in PathGrid::loadData.
PathGrid plugin: GildergreenOfBalmora.esp (246 pts, vanilla-based).
Cell plugin: Moon Sugar Madness (Alternate Entrance).ESP.
OLOB already defines a landscape-adapted PGRD (231 pts) for the same cell;
Gildergreen loads later and overwrites it -> AV on exterior arrival.

This patch re-applies OLOB's Balmora (-3,-2) PGRD after Gildergreen.
Tree mesh from Gildergreen is kept; only pathgrid is corrected.

Run: python tools/kado_gildergreen_olob_pgrd_patch.py
"""
from __future__ import annotations

import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"

OLOB_ESP = (
    MODS / "OLOB Patch Project - Luce Edition" / "Odai - Lifeblood of Balmora.esp"
)
GILD_ESP = MODS / "Gildergreen of Balmora" / "GildergreenOfBalmora.esp"

PATCH_MOD = MODS / "Kado Gildergreen Pathgrid Fix (OLOB)"
PATCH_ESP = "Kado Gildergreen OLOB Pathgrid Fix.ESP"

MASTERS = [
    "Morrowind.esm",
    "Odai - Lifeblood of Balmora.esp",
    "GildergreenOfBalmora.esp",
]

TARGET_XY = (-3, -2)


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
    if name == "Odai - Lifeblood of Balmora.esp" and OLOB_ESP.is_file():
        return OLOB_ESP
    if name == "GildergreenOfBalmora.esp" and GILD_ESP.is_file():
        return GILD_ESP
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


def extract_olob_pgrd() -> bytes:
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "out.raw"
        # --raw-with-header is obsolete but still works; --binary --output was flaky here.
        r = subprocess.run(
            [
                str(ROOT / "tes3cmd.exe"),
                "dump",
                "--raw-with-header",
                str(raw),
                "--type",
                "pgrd",
                str(OLOB_ESP),
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        if r.returncode != 0 or not raw.is_file():
            raise RuntimeError(
                f"tes3cmd raw dump failed ({r.returncode}): {r.stderr or r.stdout}"
            )
        data = raw.read_bytes()
    hdr_size = struct.unpack_from("<I", data, 4)[0]
    pos = 16 + hdr_size
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rsize = struct.unpack_from("<I", data, pos + 4)[0]
        rec = data[pos : pos + 16 + rsize]
        body = data[pos + 16 : pos + 16 + rsize]
        xy = None
        p = 0
        while p + 8 <= len(body):
            st = body[p : p + 4]
            sz = struct.unpack_from("<I", body, p + 4)[0]
            payload = body[p + 8 : p + 8 + sz]
            if st == b"DATA" and len(payload) >= 12:
                x, y, _gran, _pc = struct.unpack_from("<iiHH", payload, 0)
                xy = (x, y)
            p += 8 + sz
        if rtype == b"PGRD" and xy == TARGET_XY:
            return rec
        pos += 16 + rsize
    raise RuntimeError("OLOB PGRD Balmora (-3,-2) not found")


def write_plugin(header: bytes, records: list[bytes], out_path: Path) -> None:
    with out_path.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<II", 0, 0))
        f.write(header)
        for rec in records:
            f.write(rec)


def main() -> None:
    if not OLOB_ESP.is_file():
        raise SystemExit(f"Missing OLOB: {OLOB_ESP}")
    if not GILD_ESP.is_file():
        raise SystemExit(f"Missing Gildergreen: {GILD_ESP}")

    pgrd = extract_olob_pgrd()
    desc = (
        "Restores OLOB Balmora (-3,-2) pathgrid after Gildergreen "
        "(Andromeda/strider PathGrid::loadData CTD fix)."
    )
    header = build_header(MASTERS, 1, desc)
    PATCH_MOD.mkdir(parents=True, exist_ok=True)
    out = PATCH_MOD / PATCH_ESP
    write_plugin(header, [pgrd], out)

    dump = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--head", str(out)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    print(dump.stdout)
    pgrd_check = subprocess.run(
        [
            str(ROOT / "tes3cmd.exe"),
            "dump",
            "--type",
            "PGRD",
            "--id",
            "Balmora",
            str(out),
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    print(pgrd_check.stdout[:800])
    print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
