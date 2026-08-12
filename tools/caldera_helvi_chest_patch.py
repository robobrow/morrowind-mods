#!/usr/bin/env python3
"""Add missing CONT RP_com_chest_02_helvi for CalderaGovernorsManor DM_CalRugSend1."""
from __future__ import annotations

import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
MORROWIND_ESM = ROOT / "Data Files" / "Morrowind.esm"
CALDERA = Path(
    r"C:\Games\Morrowind mods\Mods\Caldera Governors Manor Redone\CalderaGovernorsManor.ESP"
)
OUT_DIR = Path(r"C:\Games\Morrowind mods\Mods\Kado Caldera Helvi Chest Fix (Governors Manor)")
PATCH_ESP = "Kado Caldera Helvi Chest Fix.ESP"
MASTERS = ["Morrowind.esm", "CalderaGovernorsManor.ESP"]


def build_hedr(author: str, description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += author.encode("latin-1")[:31].ljust(32, b"\x00")
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR payload size {len(payload)} != 300")
    return b"HEDR" + struct.pack("<I", 300) + payload


def build_header(masters: list[str], n_records: int) -> bytes:
    out = build_hedr(
        "Kado",
        "Adds RP_com_chest_02_helvi for CalderaGovernorsManor DM_CalRugSend1.",
        n_records,
    )
    for name in masters:
        mb = name.encode("latin-1") + b"\x00"
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + (b"\x00" * 8)
    return out


def extract_cont_record(esm: Path) -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "cont.raw"
        subprocess.run(
            [
                str(ROOT / "tes3cmd.exe"),
                "dump",
                "--raw-with-header",
                str(raw),
                "--type",
                "cont",
                "--id",
                "com_chest_02",
                str(esm),
            ],
            cwd=str(ROOT),
            check=True,
            capture_output=True,
            text=True,
        )
        data = raw.read_bytes()
    hdr_size = struct.unpack_from("<I", data, 4)[0]
    pos = 16 + hdr_size
    while pos + 16 <= len(data):
        rec_type = data[pos : pos + 4]
        rec_size = struct.unpack_from("<I", data, pos + 4)[0]
        if rec_type == b"CONT":
            return data[pos : pos + 16 + rec_size]
        pos += 16 + rec_size
    raise RuntimeError("com_chest_02 CONT record not found in Morrowind.esm")


def patch_cont_id(cont: bytes) -> bytes:
    rec_type = cont[0:4]
    rec_size = struct.unpack_from("<I", cont, 4)[0]
    rec_flags = struct.unpack_from("<I", cont, 12)[0]
    body = bytearray(cont[16 : 16 + rec_size])
    pos = 0
    while pos + 8 <= len(body):
        sub = body[pos : pos + 4]
        sz = struct.unpack_from("<I", body, pos + 4)[0] or 1
        payload = body[pos + 8 : pos + 8 + sz]
        if sub == b"NAME" and payload.split(b"\x00")[0] == b"com_chest_02":
            new_payload = b"RP_com_chest_02_helvi\x00"
            body[pos + 4 : pos + 8] = struct.pack("<I", len(new_payload))
            body[pos + 8 : pos + 8 + sz] = new_payload
            del body[pos + 8 + len(new_payload) : pos + 8 + sz]
            new_size = len(body)
            return rec_type + struct.pack("<I", new_size) + struct.pack("<II", 0, rec_flags) + bytes(body)
        pos += 8 + sz
    raise RuntimeError("NAME com_chest_02 subrecord not found")


def write_plugin(header: bytes, cont: bytes, out_path: Path) -> None:
    with out_path.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<I", 0))
        f.write(struct.pack("<I", 0))
        f.write(header)
        f.write(cont)


def main() -> int:
    if not MORROWIND_ESM.is_file():
        print(f"Missing {MORROWIND_ESM}")
        return 1
    if not CALDERA.is_file():
        print(f"Missing {CALDERA}")
        return 1

    cont = patch_cont_id(extract_cont_record(MORROWIND_ESM))
    header = build_header(MASTERS, n_records=1)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / PATCH_ESP
    write_plugin(header, cont, out_path)

    meta = OUT_DIR / "meta.ini"
    if not meta.exists():
        meta.write_text(
            "[General]\n"
            "gameName=Morrowind\n"
            "modid=0\n"
            "version=d2026.7.5\n"
            "newestVersion=\n"
            "category=0\n"
            "nexusFileStatus=1\n"
            "repository=Local\n",
            encoding="utf-8",
        )

    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")
    print("Load after CalderaGovernorsManor.ESP")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
