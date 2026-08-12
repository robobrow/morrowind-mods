#!/usr/bin/env python3
"""Strip ankle/knee/upper-leg biped grafts from Merged Objects clothing.

Why this exists
---------------
TES3Merge lists Kado BC Pants / Better Robes as masters of Merged Objects.esp,
so MO2 always sorts those Kado patches *before* Merged Objects. Any clothing
that lands *inside* Merged Objects with Left Ankle / Knee / Upper Leg grafts
still wins and can BodyPart-CTD (e.g. 1rt_BM_P_Nordic01 near Seyda Neen).

This plugin masters Merged Objects.esp so it sticks *after* the merge, and
strips only leg grafts (wrists kept on shirts).

Run: python tools/kado_post_merge_clothing_strip.py
Load after: Merged Objects.esp
"""
from __future__ import annotations

import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
MO_ESP = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\overwrite\Merged Objects.esp"
)
OUT_DIR = MODS / "Kado Post-Merge Clothing Graft Strip (BodyPart CTD Fix)"
PATCH_ESP = "Kado Post-Merge Clothing Graft Strip.ESP"
MORROWIND_ESM = ROOT / "Data Files" / "Morrowind.esm"

# Ankle / Knee / Upper Leg only (shirts may keep wrists).
DROP_INDX = {
    0x11,  # Right Ankle
    0x12,  # Left Ankle
    0x13,  # Right Knee
    0x14,  # Left Knee
    0x15,  # Right Upper Leg
    0x16,  # Left Upper Leg
}


def build_hedr(description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += b"Kado" + b"\x00" * 28
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR payload size {len(payload)} != 300")
    return b"HEDR" + struct.pack("<I", 300) + payload


def build_header(
    masters: list[tuple[str, Path]], n_records: int, description: str
) -> bytes:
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


def clot_needs_strip(rec: bytes) -> bool:
    body = rec[16:]
    p = 0
    while p + 8 <= len(body):
        st = body[p : p + 4]
        sz = struct.unpack_from("<I", body, p + 4)[0]
        payload = body[p + 8 : p + 8 + sz]
        if st == b"INDX" and payload and payload[0] in DROP_INDX:
            return True
        p += 8 + sz
    return False


def extract_all_clots(esp: Path) -> list[bytes]:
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
                str(esp),
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        if r.returncode != 0 or not raw.is_file():
            raise RuntimeError(r.stderr or r.stdout or f"tes3cmd dump failed: {esp}")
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


def strip_leg_grafts(clot_rec: bytes) -> bytes:
    rtype = clot_rec[0:4]
    rflags = struct.unpack_from("<I", clot_rec, 12)[0]
    body = clot_rec[16:]
    out = bytearray()
    p = 0
    dropping = False
    kept = 0
    while p + 8 <= len(body):
        st = body[p : p + 4]
        sz = struct.unpack_from("<I", body, p + 4)[0]
        payload = body[p + 8 : p + 8 + sz]
        chunk = body[p : p + 8 + sz]
        if st == b"INDX":
            idx = payload[0] if payload else -1
            if idx in DROP_INDX:
                dropping = True
            else:
                dropping = False
                out += chunk
                kept += 1
        elif dropping and st in (b"BNAM", b"CNAM"):
            pass
        else:
            dropping = False
            out += chunk
        p += 8 + sz
    if kept < 1:
        print(f"  note: GND-only after strip: {clot_id(clot_rec)}")
    new_body = bytes(out)
    return (
        rtype
        + struct.pack("<I", len(new_body))
        + struct.pack("<II", 0, rflags)
        + new_body
    )


def main() -> None:
    if not MO_ESP.is_file():
        raise SystemExit(f"Missing Merged Objects: {MO_ESP}")

    patched: list[bytes] = []
    for rec in extract_all_clots(MO_ESP):
        if not clot_needs_strip(rec):
            continue
        rid = clot_id(rec)
        patched.append(strip_leg_grafts(rec))
        print(f"patched [MO] {rid}")

    if not patched:
        raise SystemExit("No Merged Objects CLOT needed strip")

    desc = (
        "Post-merge: drop ankle/knee/upper-leg grafts from Merged Objects "
        "CLOT (BB 3.2 BodyPart CTD). Load after Merged Objects."
    )
    masters: list[tuple[str, Path]] = [
        ("Morrowind.esm", MORROWIND_ESM),
        ("Merged Objects.esp", MO_ESP),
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

    (OUT_DIR / "README.txt").write_text(
        "Kado Post-Merge Clothing Graft Strip (BodyPart CTD Fix)\n"
        "=======================================================\n\n"
        "Strips ankle/knee/upper-leg bipeds from clothing that survives inside\n"
        "Merged Objects.esp (e.g. 1rt_BM_P_Nordic01). Masters Merged Objects so\n"
        "MO2 keeps this plugin after the merge.\n\n"
        "Left panel: near other Kado BodyPart CTD fixes.\n"
        "Right panel: immediately after Merged Objects.esp.\n\n"
        "Regenerate: python tools/kado_post_merge_clothing_strip.py\n"
        "(after each TES3Merge re-run).\n",
        encoding="utf-8",
    )
    print(f"Wrote {out} ({out.stat().st_size} bytes, {len(patched)} CLOT)")


if __name__ == "__main__":
    main()
