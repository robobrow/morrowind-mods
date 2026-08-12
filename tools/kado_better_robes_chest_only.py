#!/usr/bin/env python3
"""Strip ankle/wrist bipeds from Better Robes (+ late robe/pants addons).

Same safer approach as kado_bc_pants_groin_only.py — do not rewrite BODY skins.

Keep Chest (robes) or Groin (pants/skirts); drop ankles/wrists/knees/upper-legs.

Sources: Better Robes, Better Robes TR, VFWE Wizard Robes, Telvanni Magister Robes,
         VA_clothes (ankle pants/skirts).
Run: python tools/kado_better_robes_chest_only.py
Load after: Merged Objects.esp (so nothing late overrides)
"""
from __future__ import annotations

import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
BR_ESP = MODS / "Better Robes" / "Better Robes.ESP"
TR_ESP = (
    MODS / "Better Robes - Updated Tamriel Rebuilt Patch" / "Better Robes TR.esp"
)
VFWE_ROBES = next(MODS.rglob("VFWE_Wizard_Robes_Addon.ESP"), None)
TELV_ROBES = next(MODS.rglob("Telvanni Magister Robes.esp"), None)
VA_CLOTHES = next(MODS.rglob("VA_clothes.ESP"), None)
OUT_DIR = MODS / "Kado Better Robes Chest-Only (BodyPart CTD Fix)"
PATCH_ESP = "Kado Better Robes Chest-Only.ESP"
MORROWIND_ESM = ROOT / "Data Files" / "Morrowind.esm"

# Keep everything except these grafts (BB 3.2 unified-skin conflict).
DROP_INDX = {
    0x08,  # Right Wrist
    0x09,  # Left Wrist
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
    """True if clothing has ankle/knee/upper-leg/wrist INDX."""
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


def strip_to_chest(clot_rec: bytes) -> bytes:
    """Drop ankle/knee/upper-leg/wrist bipeds; keep Chest/Groin/arms/feet/etc."""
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
    for esp in (BR_ESP, TR_ESP):
        if not esp.is_file():
            raise SystemExit(f"Missing {esp}")

    sources: list[tuple[Path, str]] = [
        (BR_ESP, "BR"),
        (TR_ESP, "TR"),
    ]
    for path, label in (
        (VFWE_ROBES, "VFWE"),
        (TELV_ROBES, "Telv"),
        (VA_CLOTHES, "VA"),
    ):
        if path and path.is_file():
            sources.append((path, label))
        else:
            print(f"skip optional source [{label}]: not found")

    # Earlier sources first; later sources override same IDs.
    by_id: dict[str, bytes] = {}
    for esp, label in sources:
        for rec in extract_all_clots(esp):
            if not clot_needs_strip(rec):
                continue
            rid = clot_id(rec)
            by_id[rid] = strip_to_chest(rec)
            print(f"patched [{label}] {rid}")

    patched = list(by_id.values())
    if not patched:
        raise SystemExit("No robes to patch")

    desc = (
        "Better Robes (+TR/VFWE/Telv/VA): drop ankle/knee/leg/wrist grafts "
        "(BB 3.2 BodyPart CTD). Keeps chest/groin/arms/feet. After Merged Objects."
    )
    masters: list[tuple[str, Path]] = [
        ("Morrowind.esm", MORROWIND_ESM),
        ("Better Robes.ESP", BR_ESP),
        ("Better Robes TR.esp", TR_ESP),
    ]
    for path, name in (
        (VFWE_ROBES, "VFWE_Wizard_Robes_Addon.ESP"),
        (TELV_ROBES, "Telvanni Magister Robes.esp"),
        (VA_CLOTHES, "VA_clothes.ESP"),
    ):
        if path and path.is_file():
            masters.append((name, path))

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
        [
            str(ROOT / "tes3cmd.exe"),
            "dump",
            "--type",
            "CLOT",
            "--id",
            "poisonguard robe",
            str(out),
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    print(sample.stdout)

    (OUT_DIR / "README.txt").write_text(
        "Kado Better Robes Chest-Only (BodyPart CTD Fix)\n"
        "==============================================\n\n"
        "Strips ankle/wrist bipeds from Better Robes, TR, VFWE Wizard Robes,\n"
        "Telvanni Magister Robes, and VA_clothes ankle pants/skirts.\n"
        "Keeps Chest (robes) or Groin (pants). No BODY skin rewrites.\n\n"
        "Left panel: below Better Robes TR patch (assets).\n"
        "Right panel: AFTER Merged Objects.esp (so late clothing cannot override).\n\n"
        "Regenerate: python tools/kado_better_robes_chest_only.py\n",
        encoding="utf-8",
    )
    print(f"Wrote {out} ({out.stat().st_size} bytes, {len(patched)} CLOT)")


if __name__ == "__main__":
    main()
