#!/usr/bin/env python3
"""Strip ankle/knee/upper-leg bipeds from Better Clothes pants CLOTs.

Safer alternative to rewriting Better Bodies BODY skins (that CTD'd New Game).

Why BODY retarget failed
------------------------
BB 3.2 maps human skins to unified bb\\*_Skins.nif. Retargeting those BODY
records to Pluginless split b\\b_n_* meshes changed the whole attach graph.
Better Clothes pants still graft Ma/Mk/Ml clothing bodyparts onto Left/Right
Ankle/Knee/Upper Leg. That combination corrupted NiBound during chargen
(common_pants_01 + imperial neck) — ACCESS_VIOLATION in NiBound::Update.

Safer fix (same idea as Kado FTG Pants Agt Crash Fix)
-------------------------------------------------------
Do not touch race BODY/skins. Override BC pants CLOT records to keep only the
Groin biped. Pants still use GND + groin mesh; no ankle/knee clothing grafts.

Run: python tools/kado_bc_pants_groin_only.py
Load after: Better Clothes Complete.ESP
"""
from __future__ import annotations

import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
BCC_ESP = MODS / "Better Clothes Complete" / "Better Clothes Complete.ESP"
OUT_DIR = MODS / "Kado BC Pants Groin-Only (BodyPart CTD Fix)"
PATCH_ESP = "Kado BC Pants Groin-Only.ESP"
MORROWIND_ESM = ROOT / "Data Files" / "Morrowind.esm"

# Prefer Groin (pants); also keep Chest (blouse). Drop ankles/knees/upper legs.
KEEP_INDX = {0x04, 0x03}  # Groin, Chest


# From BCC dump — all pants CLOTs with ankle biped slots.
PANTS_IDS = {
    "common_pants_01",
    "common_pants_01_a",
    "common_pants_01_e",
    "common_pants_01_u",
    "common_pants_01_z",
    "common_pants_02",
    "common_pants_02_hentus",
    "common_pants_03",
    "common_pants_03_b",
    "common_pants_03_c",
    "common_pants_04",
    "common_pants_04_b",
    "common_pants_05",
    "common_pants_06",
    "common_pants_07",
    "expensive_pants_01",
    "expensive_pants_01_a",
    "expensive_pants_01_e",
    "expensive_pants_01_u",
    "expensive_pants_01_z",
    "expensive_pants_02",
    "expensive_pants_03",
    "extravagant_pants_01",
    "extravagant_pants_02",
    "exquisite_pants_01",
    "sarandas_pants_2",
    "peakstar_pants_unique",
    "Caius_pants",
    "BM_Nordic01_pants",
    "BM_Nordic02_pants",
    "BM_Wool01_pants",
    "BM_Wool02_pants",
    "tailored_trousers",
    "Maras_Blouse",
    "BC_thong_female",
}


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


def clot_id(rec: bytes) -> str:
    body = rec[16:]
    p = 0
    while p + 8 <= len(body):
        st = body[p : p + 4]
        sz = struct.unpack_from("<I", body, p + 4)[0]
        payload = body[p + 8 : p + 8 + sz]
        if st == b"NAME":
            return payload.split(b"\x00")[0].decode("latin-1", errors="replace")
        p += 8 + sz
    raise RuntimeError("CLOT without NAME")


def extract_all_clots() -> list[bytes]:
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
                str(BCC_ESP),
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        if r.returncode != 0 or not raw.is_file():
            raise RuntimeError(r.stderr or r.stdout or "tes3cmd dump failed")
        data = raw.read_bytes()

    hdr_size = struct.unpack_from("<I", data, 4)[0]
    pos = 16 + hdr_size
    out: list[bytes] = []
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rsize = struct.unpack_from("<I", data, pos + 4)[0]
        rec = data[pos : pos + 16 + rsize]
        if rtype == b"CLOT":
            out.append(rec)
        pos += 16 + rsize
    return out


def strip_leg_bipeds(clot_rec: bytes) -> bytes:
    """Keep Groin INDX (+ its BNAM/CNAM); drop ankle/knee/upper-leg blocks."""
    rtype = clot_rec[0:4]
    rflags = struct.unpack_from("<I", clot_rec, 12)[0]
    body = clot_rec[16:]
    out = bytearray()
    p = 0
    dropping = False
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
                dropping = False
                out += chunk
                kept += 1
            else:
                dropping = True
                dropped += 1
        elif dropping and st in (b"BNAM", b"CNAM"):
            pass  # skip male/female clothing bodypart for dropped biped
        else:
            dropping = False
            out += chunk
        p += 8 + sz
    if kept < 1:
        # Allow GND-only (e.g. Maras_Blouse was ankle-only)
        print(f"  note: no Groin/Chest kept on {clot_id(clot_rec)} — GND mesh only")
    new_body = bytes(out)
    return (
        rtype
        + struct.pack("<I", len(new_body))
        + struct.pack("<II", 0, rflags)
        + new_body
    )


def main() -> None:
    if not BCC_ESP.is_file():
        raise SystemExit(f"Missing {BCC_ESP}")

    patched: list[bytes] = []
    seen: set[str] = set()
    for rec in extract_all_clots():
        rid = clot_id(rec)
        if rid not in PANTS_IDS:
            continue
        patched.append(strip_leg_bipeds(rec))
        seen.add(rid)
        print(f"patched {rid}")

    missing = sorted(PANTS_IDS - seen)
    if missing:
        raise SystemExit(f"Missing CLOT IDs in BCC: {missing}")

    desc = (
        "Better Clothes pants: Groin biped only. Prevents Left Ankle/Knee "
        "BodyPart NiBound CTD with BB 3.2 unified skins (chargen/Seyda)."
    )
    masters = [
        ("Morrowind.esm", MORROWIND_ESM),
        ("Better Clothes Complete.ESP", BCC_ESP),
    ]
    header = build_header(masters, len(patched), desc)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / PATCH_ESP
    with out.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<II", 0, 0))
        f.write(header)
        for rec in patched:
            f.write(rec)

    dump = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--head", str(out)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    print(dump.stdout)
    if dump.returncode != 0:
        raise SystemExit(dump.stderr)

    sample = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--type", "CLOT", "--id", "common_pants_01", str(out)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    print(sample.stdout)

    (OUT_DIR / "README.txt").write_text(
        "Kado BC Pants Groin-Only (BodyPart CTD Fix)\n"
        "==========================================\n\n"
        "Strips ankle/knee/upper-leg bipeds from 32 Better Clothes pants CLOTs.\n"
        "Keeps Groin only. Does not change Better Bodies skin BODY records.\n\n"
        "Left panel: below Better Clothes Complete (or Bodypart Race Fix).\n"
        "Right panel: after Better Clothes Complete.ESP\n"
        "  (after Bodypart Race Fix.ESP is fine too).\n\n"
        "Regenerate: python tools/kado_bc_pants_groin_only.py\n",
        encoding="utf-8",
    )
    print(f"Wrote {out} ({out.stat().st_size} bytes, {len(patched)} CLOT)")


if __name__ == "__main__":
    main()
