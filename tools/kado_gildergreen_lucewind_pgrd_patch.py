#!/usr/bin/env python3
"""Restore Balmora Lucewind (-3,-2) pathgrid after GildergreenOfBalmora.

Crash (MWSE.log 2026-07-18): Andromeda -> Balmora CTD in PathGrid::loadData.
PathGrid plugin: GildergreenOfBalmora.esp (246 pts, vanilla-based).
Cell plugin: Lucewind Balmora Merchants Addon No OLOB.ESP.
OLOB is not in the active load order; Balmora Lucewind defines the landscape-
adapted PGRD (250 pts). Gildergreen loads later and overwrites it -> AV.

This patch re-applies Balmora Lucewind's Balmora (-3,-2) PGRD after Gildergreen.
Tree mesh from Gildergreen is kept; only pathgrid is corrected.

Run: python tools/kado_gildergreen_lucewind_pgrd_patch.py
"""
from __future__ import annotations

import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"

LUCE_ESP = MODS / "Lucewind - Balmora" / "Balmora Lucewind.ESP"
GILD_ESP = MODS / "Gildergreen of Balmora" / "GildergreenOfBalmora.esp"

PATCH_MOD = MODS / "Kado Gildergreen Pathgrid Fix (Lucewind)"
PATCH_ESP = "Kado Gildergreen Lucewind Pathgrid Fix.ESP"

MASTERS = [
    "Morrowind.esm",
    "Balmora Lucewind.ESP",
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
    if name == "Balmora Lucewind.ESP" and LUCE_ESP.is_file():
        return LUCE_ESP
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


def extract_luce_pgrd() -> bytes:
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "out.raw"
        r = subprocess.run(
            [
                str(ROOT / "tes3cmd.exe"),
                "dump",
                "--raw-with-header",
                str(raw),
                "--type",
                "pgrd",
                str(LUCE_ESP),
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
    raise RuntimeError("Balmora Lucewind PGRD Balmora (-3,-2) not found")


def write_plugin(header: bytes, records: list[bytes], out_path: Path) -> None:
    with out_path.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<II", 0, 0))
        f.write(header)
        for rec in records:
            f.write(rec)


def main() -> None:
    if not LUCE_ESP.is_file():
        raise SystemExit(f"Missing Lucewind: {LUCE_ESP}")
    if not GILD_ESP.is_file():
        raise SystemExit(f"Missing Gildergreen: {GILD_ESP}")

    pgrd = extract_luce_pgrd()
    desc = (
        "Restores Balmora Lucewind (-3,-2) pathgrid after Gildergreen "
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
    print(pgrd_check.stdout[:400])
    print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
