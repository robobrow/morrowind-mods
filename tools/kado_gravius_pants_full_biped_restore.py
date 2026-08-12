#!/usr/bin/env python3
"""Restore full Better Clothes bipeds for Gravius pants after Groin-Only.

Hypothesis (Census door ForceGreeting freeze):
  IO Imperials puts common_pants_04_b on chargen captain (Sellus Gravius).
  Kado BC Pants Groin-Only last-writes that CLOT to groin-only.
  ForceGreeting forces a dialog render of Gravius in silver cuirass +
  TD skirt armor + stripped pants — candidate BodyPart/NiBound hang.

This ESP copies the FULL Better Clothes Complete CLOT for:
  - common_pants_04_b  (Gravius)
  - common_pants_04    (same family; restore together)

Load AFTER Kado BC Pants Groin-Only.ESP.

Run: python tools/kado_gravius_pants_full_biped_restore.py
"""
from __future__ import annotations

import struct
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
BCC = MODS / "Better Clothes Complete" / "Better Clothes Complete.ESP"
GROIN = (
    MODS
    / "Kado BC Pants Groin-Only (BodyPart CTD Fix)"
    / "Kado BC Pants Groin-Only.ESP"
)
OUT_DIR = MODS / "Kado Gravius Pants Full Biped Restore"
OUT_ESP = "Kado Gravius Pants Full Biped Restore.ESP"
MORROWIND = ROOT / "Data Files" / "Morrowind.esm"

RESTORE_IDS = {"common_pants_04_b", "common_pants_04"}


def build_hedr(description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += b"Kado" + b"\x00" * 28
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR {len(payload)}")
    return b"HEDR" + struct.pack("<I", 300) + payload


def build_header(masters: list[tuple[str, Path]], n_records: int, desc: str) -> bytes:
    out = build_hedr(desc, n_records)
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
            return payload.split(b"\x00")[0].decode("latin-1", "replace")
        p += 8 + sz
    raise RuntimeError("CLOT without NAME")


def extract_clots(path: Path) -> dict[str, bytes]:
    r = subprocess.run(
        [
            str(ROOT / "tes3cmd.exe"),
            "dump",
            "--raw-with-header",
            "-",
            "--type",
            "CLOT",
            str(path),
        ],
        cwd=str(ROOT),
        capture_output=True,
    )
    # tes3cmd may not support stdout '-' — use temp file
    import tempfile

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
                str(path),
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        if r.returncode != 0 or not raw.is_file():
            raise RuntimeError(r.stderr or r.stdout or "tes3cmd failed")
        data = raw.read_bytes()

    hdr = struct.unpack_from("<I", data, 4)[0]
    pos = 16 + hdr
    out: dict[str, bytes] = {}
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rsize = struct.unpack_from("<I", data, pos + 4)[0]
        rec = data[pos : pos + 16 + rsize]
        if rtype == b"CLOT":
            out[clot_id(rec)] = rec
        pos += 16 + rsize
    return out


def count_indx(rec: bytes) -> int:
    body = rec[16:]
    n = 0
    p = 0
    while p + 8 <= len(body):
        st = body[p : p + 4]
        sz = struct.unpack_from("<I", body, p + 4)[0]
        if st == b"INDX":
            n += 1
        p += 8 + sz
    return n


def main() -> int:
    for p in (BCC, GROIN, MORROWIND):
        if not p.is_file():
            raise SystemExit(f"Missing {p}")

    bcc = extract_clots(BCC)
    groin = extract_clots(GROIN)
    restored: list[bytes] = []
    for rid in sorted(RESTORE_IDS):
        if rid not in bcc:
            raise SystemExit(f"{rid} missing from Better Clothes Complete")
        if rid not in groin:
            print(f"WARN: {rid} not in Groin-Only (still restoring from BCC)")
        rec = bcc[rid]
        print(
            f"restore {rid}: BCC indx={count_indx(rec)} "
            f"GroinOnly indx={count_indx(groin[rid]) if rid in groin else 'n/a'}"
        )
        restored.append(rec)

    desc = (
        "Restore full BC bipeds for common_pants_04/_04_b after Groin-Only. "
        "Gravius (IO Imperials) wears 04_b - Census ForceGreeting test."
    )
    masters = [
        ("Morrowind.esm", MORROWIND),
        ("Better Clothes Complete.ESP", BCC),
        ("Kado BC Pants Groin-Only.ESP", GROIN),
    ]
    header = build_header(masters, len(restored), desc)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / OUT_ESP
    with out.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<II", 0, 0))
        f.write(header)
        for rec in restored:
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

    (OUT_DIR / "README.txt").write_text(
        "Kado Gravius Pants Full Biped Restore\n"
        "=====================================\n\n"
        "Treats Kado BC Pants Groin-Only as the Census-door culprit for Gravius.\n\n"
        "IO - Imperials puts common_pants_04_b on chargen captain (Sellus Gravius).\n"
        "Groin-Only strips that CLOT to groin biped only. This ESP restores the\n"
        "full Better Clothes Complete biped set for:\n"
        "  - common_pants_04_b\n"
        "  - common_pants_04\n\n"
        "Left: below Kado BC Pants Groin-Only.\n"
        "Right: AFTER Kado BC Pants Groin-Only.ESP.\n\n"
        "Test: Quick Start → Census door. If Gravius talks, Groin-Only was involved.\n"
        "Tradeoff: 04/04_b pants regain ankle/knee grafts (BodyPart CTD risk on those\n"
        "two CLOTs only; other Groin-Only pants stay stripped).\n\n"
        "Regenerate: python tools/kado_gravius_pants_full_biped_restore.py\n",
        encoding="utf-8",
    )
    meta = OUT_DIR / "meta.ini"
    if not meta.exists():
        meta.write_text(
            "[General]\ngameName=Morrowind\nmodid=0\nversion=d2026.7.22\n"
            "repository=Local\n",
            encoding="utf-8",
        )

    print(f"Wrote {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
