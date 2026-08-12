#!/usr/bin/env python3
"""Strip ankle/knee/upper-leg bipeds from FTG Velvet Hand pants.

Hayman Kard (_hayman kard2_vn) is FTG race `agt`. FTG_Pants_VanillaBodyFix maps
_VelHand_pants_vn to common_pants_01_* bodyparts; attaching Left Ankle / neck on
agt CTDs in Ebonheart (NiBound::Update / BodyPart).

Keep Groin only so the GND pants mesh still shows without biped grafts.

Run: python tools/kado_ftg_pants_agt_crash_fix.py
Load after: FTG_Pants_VanillaBodyFix.esp
"""
from __future__ import annotations

import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
PANTS_ESP = MODS / "FTG_Pants_VanillaBodyFix" / "FTG_Pants_VanillaBodyFix.esp"
FTG_ESP = next(
    p
    for p in MODS.rglob("FTG.esp")
    if "tes3cmdbck" not in str(p).lower() and "Pants" not in p.name
)
OUT_DIR = MODS / "Kado FTG Velvet Hand Pants Agt Crash Fix"
PATCH_ESP = "Kado FTG Velvet Hand Pants Agt Crash Fix.ESP"
CLOT_ID = "_VelHand_pants_vn"

# Keep Groin (0x04). Drop ankles/knees/upper legs.
KEEP_INDX = {0x04}


def build_hedr(description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += b"Kado" + b"\x00" * 28
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR payload size {len(payload)} != 300")
    return b"HEDR" + struct.pack("<I", 300) + payload


def build_header(masters: list[tuple[str, Path]], n_records: int, description: str) -> bytes:
    out = build_hedr(description, n_records)
    for name, path in masters:
        mb = name.encode("latin-1") + b"\x00"
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack("<Q", path.stat().st_size)
    return out


def extract_clot() -> bytes:
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "out.raw"
        r = subprocess.run(
            [
                str(ROOT / "tes3cmd.exe"),
                "dump",
                "--raw-with-header",
                str(raw),
                "--type",
                "CLOT",
                "--id",
                CLOT_ID,
                str(PANTS_ESP),
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        if r.returncode != 0 or not raw.is_file():
            raise RuntimeError(r.stderr or r.stdout)
        data = raw.read_bytes()
    hdr_size = struct.unpack_from("<I", data, 4)[0]
    pos = 16 + hdr_size
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rsize = struct.unpack_from("<I", data, pos + 4)[0]
        if rtype == b"CLOT":
            return data[pos : pos + 16 + rsize]
        pos += 16 + rsize
    raise RuntimeError(f"{CLOT_ID} not found")


def strip_leg_bipeds(clot_rec: bytes) -> bytes:
    rtype = clot_rec[0:4]
    rflags = struct.unpack_from("<I", clot_rec, 12)[0]
    body = clot_rec[16:]
    out = bytearray()
    p = 0
    skip_next_bnam = False
    kept = 0
    dropped = 0
    while p + 8 <= len(body):
        st = body[p : p + 4]
        sz = struct.unpack_from("<I", body, p + 4)[0]
        payload = body[p + 8 : p + 8 + sz]
        chunk = body[p : p + 8 + sz]
        if st == b"INDX":
            idx = payload[0] if payload else -1
            if idx in KEEP_INDX:
                out += chunk
                skip_next_bnam = False
                kept += 1
            else:
                skip_next_bnam = True
                dropped += 1
        elif st == b"BNAM" and skip_next_bnam:
            skip_next_bnam = False
        else:
            out += chunk
            skip_next_bnam = False
        p += 8 + sz
    if kept < 1:
        raise RuntimeError("Groin biped not kept")
    print(f"kept INDX={kept}, dropped INDX={dropped}")
    new_body = bytes(out)
    return (
        rtype
        + struct.pack("<I", len(new_body))
        + struct.pack("<I", 0)
        + struct.pack("<I", rflags)
        + new_body
    )


def main() -> None:
    if not PANTS_ESP.is_file():
        raise SystemExit(f"Missing {PANTS_ESP}")
    if not FTG_ESP.is_file():
        raise SystemExit(f"Missing FTG.esp")

    clot = strip_leg_bipeds(extract_clot())
    desc = (
        "FTG _VelHand_pants_vn: Groin biped only (agt/Hayman Ebonheart "
        "Left Ankle BodyPart CTD fix)."
    )
    masters = [
        ("Morrowind.esm", ROOT / "Data Files" / "Morrowind.esm"),
        ("FTG.esp", FTG_ESP),
        ("FTG_Pants_VanillaBodyFix.esp", PANTS_ESP),
    ]
    header = build_header(masters, 1, desc)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / PATCH_ESP
    with out.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<II", 0, 0))
        f.write(header)
        f.write(clot)

    dump = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--head", str(out)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    print(dump.stdout)
    dump2 = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--id", CLOT_ID, str(out)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    print(dump2.stdout[:1200])
    (OUT_DIR / "README.txt").write_text(
        "Kado FTG Velvet Hand Pants Agt Crash Fix\n"
        "============================\n\n"
        "Hayman Kard (race agt) wears _VelHand_pants_vn. The VanillaBodyFix maps\n"
        "ankle/knee/upper-leg slots to common_pants_01_* bodyparts that CTD on agt\n"
        "in Ebonheart (boat arrival).\n\n"
        "This plugin keeps only the Groin biped.\n\n"
        "Load after FTG_Pants_VanillaBodyFix.esp\n"
        "Regenerate: python tools/kado_ftg_pants_agt_crash_fix.py\n",
        encoding="utf-8",
    )
    print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
