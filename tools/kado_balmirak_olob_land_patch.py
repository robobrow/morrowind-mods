#!/usr/bin/env python3
"""Restore OLOB LAND (+ required LTEX) under west Balmora after Balmirak.

LAND-only patches trigger MWSE/engine "Missing land texture record" floods
(one warning per VTEX index). Ship the OLOB LTEX entries referenced by those
LAND records so load is clean.

Targets: LAND (-3,-2), (-4,-2), (-4,-3)

Run: python tools/kado_balmirak_olob_land_patch.py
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
BALMIRAK_ESP = MODS / "Balmirak" / "MOBalmirak3.esp"

PATCH_MOD = MODS / "Kado Balmirak Land Fix (OLOB)"
PATCH_ESP = "Kado Balmirak Land Fix (OLOB).ESP"

MASTERS = [
    "Morrowind.esm",
    "Odai - Lifeblood of Balmora.esp",
    "MOBalmirak3.esp",
]

TARGET_XY = {(-3, -2), (-4, -2), (-4, -3)}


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
    if name == "MOBalmirak3.esp" and BALMIRAK_ESP.is_file():
        return BALMIRAK_ESP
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


def iter_records(data: bytes):
    hdr_size = struct.unpack_from("<I", data, 4)[0]
    pos = 16 + hdr_size
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rsize = struct.unpack_from("<I", data, pos + 4)[0]
        rec = data[pos : pos + 16 + rsize]
        yield rtype, rec
        pos += 16 + rsize


def subrecords(rec: bytes):
    rsize = struct.unpack_from("<I", rec, 4)[0]
    body = rec[16 : 16 + rsize]
    p = 0
    while p + 8 <= len(body):
        st = body[p : p + 4]
        sz = struct.unpack_from("<I", body, p + 4)[0]
        payload = body[p + 8 : p + 8 + sz]
        yield st, payload
        p += 8 + sz


def land_xy(rec: bytes) -> tuple[int, int] | None:
    for st, payload in subrecords(rec):
        if st == b"INTV" and len(payload) >= 8:
            return struct.unpack_from("<ii", payload, 0)
    return None


def land_vtex_indices(rec: bytes) -> set[int]:
    """VTEX is 16x16 ushorts (512 bytes)."""
    out: set[int] = set()
    for st, payload in subrecords(rec):
        if st == b"VTEX" and len(payload) >= 2:
            n = len(payload) // 2
            idxs = struct.unpack_from(f"<{n}H", payload, 0)
            out.update(idxs)
    return out


def ltex_intv(rec: bytes) -> int | None:
    for st, payload in subrecords(rec):
        if st == b"INTV" and len(payload) >= 4:
            return struct.unpack_from("<I", payload, 0)[0]
    return None


def raw_dump(types: list[str]) -> bytes:
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "out.raw"
        cmd = [
            str(ROOT / "tes3cmd.exe"),
            "dump",
            "--raw-with-header",
            str(raw),
        ]
        for t in types:
            cmd.extend(["--type", t])
        cmd.append(str(OLOB_ESP))
        r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
        if r.returncode != 0 or not raw.is_file():
            raise RuntimeError(
                f"tes3cmd raw dump failed ({r.returncode}): {r.stderr or r.stdout}"
            )
        return raw.read_bytes()


def extract_land_and_ltex() -> tuple[list[bytes], list[bytes]]:
    data = raw_dump(["land", "ltex"])

    lands: dict[tuple[int, int], bytes] = {}
    ltex_by_intv: dict[int, bytes] = {}

    for rtype, rec in iter_records(data):
        if rtype == b"LAND":
            xy = land_xy(rec)
            if xy in TARGET_XY:
                lands[xy] = rec
        elif rtype == b"LTEX":
            idx = ltex_intv(rec)
            if idx is not None:
                ltex_by_intv[idx] = rec

    missing = TARGET_XY - set(lands)
    if missing:
        raise RuntimeError(f"OLOB missing LAND for {sorted(missing)}")

    needed: set[int] = set()
    for rec in lands.values():
        needed |= land_vtex_indices(rec)
    # Index 0 is often default/empty; still include if present
    needed.discard(0)

    missing_tex = sorted(i for i in needed if i not in ltex_by_intv)
    if missing_tex:
        # Fall back: ship every OLOB LTEX (indices may come from masters)
        print(
            f"Note: {len(missing_tex)} VTEX indices not in OLOB LTEX "
            f"(likely vanilla masters); including all {len(ltex_by_intv)} OLOB LTEX."
        )
        ltex_list = [ltex_by_intv[i] for i in sorted(ltex_by_intv)]
    else:
        ltex_list = [ltex_by_intv[i] for i in sorted(needed) if i in ltex_by_intv]
        print(f"Including {len(ltex_list)} OLOB LTEX for {len(needed)} VTEX indices.")

    land_list = [lands[xy] for xy in sorted(TARGET_XY)]
    return land_list, ltex_list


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
    if not BALMIRAK_ESP.is_file():
        raise SystemExit(f"Missing Balmirak: {BALMIRAK_ESP}")

    lands, ltexs = extract_land_and_ltex()
    # LTEX before LAND (engine expects textures defined first)
    records = ltexs + lands
    desc = (
        "Restores OLOB LAND+LTEX for Balmora (-3,-2)/(-4,-2)/(-4,-3) after "
        "Balmirak. Includes LTEX to stop missing land texture load spam."
    )
    header = build_header(MASTERS, len(records), desc)
    PATCH_MOD.mkdir(parents=True, exist_ok=True)
    out_path = PATCH_MOD / PATCH_ESP
    write_plugin(header, records, out_path)

    dump = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--type", "tes3", str(out_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    print(dump.stdout or dump.stderr)
    print(f"Wrote {out_path}")
    print(f"  LTEX: {len(ltexs)}  LAND: {len(lands)}  total records: {len(records)}")


if __name__ == "__main__":
    main()
