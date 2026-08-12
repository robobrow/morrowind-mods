#!/usr/bin/env python3
"""Retarget Better Bodies 3.2 human BODY MODLs onto BB 3.0 Pluginless split meshes.

Root cause (Seyda CTD 2026-07-19 MWSE.log):
  BodyPart::setupHumanoidNodes + Warnings BC_common_pants_* Ma/Mk/Ml
  Better Bodies.esp from 3.2 maps every human part to unified bb\\*_Skins.nif.
  Better Clothes ankle/knee/upper-leg clothing bodyparts then fail to attach.

Keeps Argonian/Khajiit BODY records unchanged (3.2 beast skins).
Human chest/hand (no dedicated Pluginless file) → *_skins.nif.
*.1st hands → Pluginless hand(s).1st.nif when present.

Run: python tools/kado_bb_pluginless_body_retarget.py
Load after: Better Bodies.esp
Left panel: below Better Bodies 3.0 Pluginless
"""
from __future__ import annotations

import re
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
BB32_ESP = MODS / "Better Bodies 3.2 (Better Beasts)" / "Better Bodies.esp"
PLUGINLESS_B = MODS / "Better Bodies 3.0 Pluginless" / "meshes" / "b"
OUT_DIR = MODS / "Kado BB Pluginless Body Retarget (3.2 ESP)"
PATCH_ESP = "Kado BB Pluginless Body Retarget.ESP"
MORROWIND_ESM = ROOT / "Data Files" / "Morrowind.esm"

BEAST = ("argonian", "khajiit")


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


def pluginless_index() -> dict[str, str]:
    return {p.name.lower(): p.name for p in PLUGINLESS_B.glob("*.nif")}


def resolve_modl(body_id: str, files: dict[str, str]) -> str | None:
    low = body_id.lower()
    if any(b in low for b in BEAST):
        return None

    # Prefer exact ID → mesh name
    candidates: list[str] = [f"{body_id}.nif".lower()]

    # Chest / 3rd-person hand → skins
    m = re.match(r"^(b_n_.+_[mf])_(chest|hand|hands)$", low)
    if m:
        candidates.append(f"{m.group(1)}_skins.nif")

    # 1st-person hand naming quirks
    if low.endswith("_hand.1st"):
        candidates.append(low.replace("_hand.1st", "_hands.1st") + ".nif")
        candidates.append(low + ".nif")
    if low.endswith("_hands.1st"):
        candidates.append(low.replace("_hands.1st", "_hand.1st") + ".nif")
        candidates.append(low + ".nif")

    for c in candidates:
        if c in files:
            return f"b\\{files[c]}"
    return None


def extract_all_body_records() -> list[bytes]:
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "bodies.raw"
        r = subprocess.run(
            [
                str(ROOT / "tes3cmd.exe"),
                "dump",
                "--raw-with-header",
                str(raw),
                "--type",
                "BODY",
                str(BB32_ESP),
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
        if rtype == b"BODY":
            out.append(rec)
        pos += 16 + rsize
    if not out:
        raise RuntimeError("No BODY records extracted from Better Bodies.esp")
    return out


def body_id(rec: bytes) -> str:
    body = rec[16:]
    pos = 0
    while pos + 8 <= len(body):
        sub = body[pos : pos + 4]
        sz = struct.unpack_from("<I", body, pos + 4)[0]
        if sz == 0:
            sz = 1
        payload = body[pos + 8 : pos + 8 + sz]
        if sub == b"NAME":
            return payload.split(b"\x00")[0].decode("latin-1", errors="replace")
        pos += 8 + sz
    raise RuntimeError("BODY without NAME")


def patch_modl(rec: bytes, new_modl: str) -> bytes:
    rtype = rec[0:4]
    rflags = struct.unpack_from("<I", rec, 12)[0]
    body = bytearray(rec[16:])
    pos = 0
    found = False
    while pos + 8 <= len(body):
        sub = body[pos : pos + 4]
        sz = struct.unpack_from("<I", body, pos + 4)[0]
        if sz == 0:
            sz = 1
        if sub == b"MODL":
            new_payload = new_modl.encode("latin-1") + b"\x00"
            body[pos + 4 : pos + 8] = struct.pack("<I", len(new_payload))
            # replace payload; shrink/grow
            del body[pos + 8 : pos + 8 + sz]
            body[pos + 8 : pos + 8] = new_payload
            found = True
            break
        pos += 8 + sz
    if not found:
        raise RuntimeError(f"MODL missing on BODY {body_id(rec)}")
    new_size = len(body)
    return rtype + struct.pack("<I", new_size) + struct.pack("<II", 0, rflags) + bytes(body)


def main() -> None:
    if not BB32_ESP.is_file():
        raise SystemExit(f"Missing {BB32_ESP}")
    if not PLUGINLESS_B.is_dir():
        raise SystemExit(f"Missing {PLUGINLESS_B}")

    files = pluginless_index()
    records = extract_all_body_records()
    patched: list[bytes] = []
    skipped_beast = 0
    skipped_no_mesh = 0

    for rec in records:
        rid = body_id(rec)
        target = resolve_modl(rid, files)
        if target is None:
            if any(b in rid.lower() for b in BEAST):
                skipped_beast += 1
            else:
                skipped_no_mesh += 1
                print(f"SKIP (no pluginless mesh): {rid}")
            continue
        patched.append(patch_modl(rec, target))

    if not patched:
        raise SystemExit("Nothing to patch")

    masters = [
        ("Morrowind.esm", MORROWIND_ESM),
        ("Better Bodies.esp", BB32_ESP),
    ]
    desc = (
        "Retarget human Better Bodies 3.2 BODY paths to BB 3.0 Pluginless "
        "split meshes (b\\b_n_*). Beasts keep 3.2. Fixes BC pants Ma/Mk/Ml CTD."
    )
    header = build_header(masters, len(patched), desc)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / PATCH_ESP
    with out_path.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<II", 0, 0))
        f.write(header)
        for rec in patched:
            f.write(rec)

    readme = OUT_DIR / "README.txt"
    readme.write_text(
        "Kado BB Pluginless Body Retarget (3.2 ESP)\n"
        "==========================================\n\n"
        "Requires: Better Bodies 3.2 (Better Beasts) + Better Bodies 3.0 Pluginless\n"
        "Left panel: below Better Bodies 3.0 Pluginless\n"
        "Right panel: after Better Bodies.esp\n\n"
        f"Patched BODY records: {len(patched)}\n"
        f"Beast skipped: {skipped_beast}\n"
        f"Human skipped (no mesh): {skipped_no_mesh}\n\n"
        "Regenerate: python tools/kado_bb_pluginless_body_retarget.py\n",
        encoding="utf-8",
    )

    # Verify header
    r = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--head", str(out_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    print(r.stdout)
    if r.returncode != 0:
        raise SystemExit(r.stderr)
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes, {len(patched)} BODY)")
    print(f"beast_skipped={skipped_beast} human_no_mesh={skipped_no_mesh}")


if __name__ == "__main__":
    main()
