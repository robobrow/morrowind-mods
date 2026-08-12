#!/usr/bin/env python3
"""Stub MISC key CS_FairKey for Twin Lamps Camonna Tong patch + Casino Gambling MWSE."""
from __future__ import annotations

import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
MORROWIND_ESM = ROOT / "Data Files" / "Morrowind.esm"
OUT_DIR = Path(r"C:\Games\Morrowind mods\Mods\Kado CS FairKey Stub (Twin Lamps Camonna Tong)")
PATCH_ESP = "Kado CS FairKey Stub.ESP"
MASTERS = ["Morrowind.esm"]
# Vanilla keys are MISC with Key_For_Lock; clone a simple one, then rename.
SOURCE_KEY = "key_assarnud"
NEW_ID = b"CS_FairKey"
NEW_NAME = b"Fair Helas Key"


def build_hedr(author: str, description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += author.encode("latin-1")[:31].ljust(32, b"\x00")
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR payload size {len(payload)} != 300")
    return b"HEDR" + struct.pack("<I", 300) + payload


def master_size(name: str) -> int:
    if name == "Morrowind.esm":
        p = MORROWIND_ESM
    else:
        p = ROOT / "Data Files" / name
    return p.stat().st_size if p.is_file() else 0


def build_header(masters: list[str], n_records: int) -> bytes:
    out = build_hedr(
        "Kado",
        "Defines CS_FairKey (Fair Helas) for Twin Lamps Camonna Tong patch; Casino Gambling MWSE omitted this key.",
        n_records,
    )
    for name in masters:
        mb = name.encode("latin-1") + b"\x00"
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack("<Q", master_size(name))
    return out


def extract_misc_key(esm: Path) -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "key.raw"
        subprocess.run(
            [
                str(ROOT / "tes3cmd.exe"),
                "dump",
                "--raw-with-header",
                str(raw),
                "--type",
                "misc",
                "--id",
                SOURCE_KEY,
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
        if rec_type == b"MISC":
            return data[pos : pos + 16 + rec_size]
        pos += 16 + rec_size
    raise RuntimeError(f"{SOURCE_KEY} MISC not found in Morrowind.esm")


def patch_misc_key(rec: bytes) -> bytes:
    rec_type = rec[0:4]
    rec_size = struct.unpack_from("<I", rec, 4)[0]
    rec_flags = struct.unpack_from("<I", rec, 12)[0]
    body = bytearray(rec[16 : 16 + rec_size])
    pos = 0
    while pos + 8 <= len(body):
        sub = body[pos : pos + 4]
        sz = struct.unpack_from("<I", body, pos + 4)[0] or 1
        if sub in (b"NAME", b"FNAM"):
            new_payload = (NEW_ID if sub == b"NAME" else NEW_NAME) + b"\x00"
            # Rebuild: size + payload, then rest (avoid bytearray slice-assign + del corruption)
            body = (
                body[: pos + 4]
                + struct.pack("<I", len(new_payload))
                + new_payload
                + body[pos + 8 + sz :]
            )
            sz = len(new_payload)
        pos += 8 + sz
    new_size = len(body)
    return (
        rec_type
        + struct.pack("<I", new_size)
        + struct.pack("<II", 0, rec_flags)
        + bytes(body)
    )


def main() -> int:
    if not MORROWIND_ESM.is_file():
        print(f"Missing {MORROWIND_ESM}")
        return 1
    misc = patch_misc_key(extract_misc_key(MORROWIND_ESM))
    header = build_header(MASTERS, n_records=1)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / PATCH_ESP
    with out_path.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<I", 0))
        f.write(struct.pack("<I", 0))
        f.write(header)
        f.write(misc)
    meta = OUT_DIR / "meta.ini"
    if not meta.exists():
        meta.write_text(
            "[General]\ngameName=Morrowind\nmodid=0\nversion=1.0.0\n"
            "repository=Local\nnexusFileStatus=1\n",
            encoding="utf-8",
        )
    (OUT_DIR / "README.txt").write_text(
        "Kado CS FairKey Stub\n"
        "====================\n"
        "Defines MISC key CS_FairKey (display: Fair Helas Key) so\n"
        "OAAB Brother Junipers Twin Lamps - Camonna Tong Compatibility Patch\n"
        "can put the key on Galyn Arvel. Casino Gambling MWSE never ships this object.\n\n"
        "Load after the Twin Lamps Camonna Tong patch (or anywhere after masters).\n",
        encoding="utf-8",
    )
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")
    subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--head", str(out_path)],
        cwd=str(ROOT),
        check=False,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
