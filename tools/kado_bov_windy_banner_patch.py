#!/usr/bin/env python3
"""Fix BoV s3_banner02_windy CTD: ACTI override to static mesh (no broken windy tex / script).

Replaces the old cell-deleter ESP (invalid FRMR / MGE-incompatible).

Output: Mods/Kado BoV Windy Banner Texture Fix/Kado BoV Windy Banner Fix.ESP
Load after BoV.esm (and BoV_addon.esp if enabled).

Asset overrides: patched NIFs + DDS paths in the same mod folder.
"""
from __future__ import annotations

import struct
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"
BOV_MOD = MODS / "Kado BoV Windy Banner Texture Fix"
ESP_NAME = "Kado BoV Windy Banner Fix.ESP"
OLD_ESP_NAME = "Kado BoV Windy Banner Remover.ESP"
BOV_ESM = "BoV.esm"
WINDY_ID = "s3_banner02_windy"
STATIC_MESH = b"dbs/dbs_bathbann.nif\x00"
DISPLAY_NAME = b"Bath House\x00"

OLD_TEX = b"dbs\\dbs_banner_bath_03a.dds"
NEW_TEX = b"dbs_banner_bath_03a.dds" + b"\x00" * (len(OLD_TEX) - len(b"dbs_banner_bath_03a.dds"))


def build_hedr(description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += b"Kado" + b"\x00" * 28
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR payload size {len(payload)} != 300")
    return b"HEDR" + struct.pack("<I", 300) + payload


def build_header(masters: list[str], n_records: int, description: str) -> bytes:
    out = build_hedr(description, n_records)
    for name in masters:
        p = DATA / name if name in ("Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm") else None
        if p is None or not p.is_file():
            p = next(MODS.rglob(name), None)
        if p is None or not p.is_file():
            raise FileNotFoundError(name)
        mb = name.encode("latin-1") + b"\x00"
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack("<Q", p.stat().st_size)
    return out


def pack_sub(stype: bytes, payload: bytes) -> bytes:
    return stype + struct.pack("<I", len(payload)) + payload


def build_acti_override() -> bytes:
    body = pack_sub(b"NAME", WINDY_ID.encode("latin-1") + b"\x00")
    body += pack_sub(b"MODL", STATIC_MESH)
    body += pack_sub(b"FNAM", DISPLAY_NAME)
    # Omit SCRI — strips OutsideBanner script that swaps windy mesh at runtime.
    return b"ACTI" + struct.pack("<I", len(body)) + struct.pack("<II", 0, 0) + body


def patch_nif(path: Path) -> None:
    data = bytearray(path.read_bytes())
    if OLD_TEX not in data:
        raise RuntimeError(f"texture path not found in {path.name}")
    data = data.replace(OLD_TEX, NEW_TEX)
    path.write_bytes(data)


def write_assets() -> None:
    src_tex = MODS / "BoV" / "Textures" / "dbs" / "dbs_banner_bath_03a.dds"
    if not src_tex.is_file():
        raise FileNotFoundError(src_tex)

    flat = BOV_MOD / "Textures" / "dbs_banner_bath_03a.dds"
    flat.parent.mkdir(parents=True, exist_ok=True)
    flat.write_bytes(src_tex.read_bytes())

    cap = BOV_MOD / "Textures" / "dbs" / "dbs_banner_bath_03a.dds"
    cap.parent.mkdir(parents=True, exist_ok=True)
    cap.write_bytes(src_tex.read_bytes())

    mesh_dir = BOV_MOD / "Meshes" / "dbs"
    mesh_dir.mkdir(parents=True, exist_ok=True)
    for name in ("dbs_bathbann.nif", "dbs_bathbann_windy.nif"):
        src = MODS / "BoV" / "Meshes" / "dbs" / name
        dst = mesh_dir / name
        dst.write_bytes(src.read_bytes())
        patch_nif(dst)


def main() -> int:
    BOV_MOD.mkdir(parents=True, exist_ok=True)
    write_assets()

    desc = (
        "Override s3_banner02_windy: static bath banner mesh, no OutsideBanner script "
        "(fixes broken windy dds CTD on Balmora/travel load)."
    )
    header = build_header([BOV_ESM], 1, desc)
    record = build_acti_override()
    out = BOV_MOD / ESP_NAME
    with out.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<I", 0))
        f.write(struct.pack("<I", 0))
        f.write(header)
        f.write(record)

    old = BOV_MOD / OLD_ESP_NAME
    if old.is_file():
        old.unlink()
        print(f"Removed obsolete {OLD_ESP_NAME}")

    subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", str(out)],
        cwd=str(ROOT),
        check=True,
    )
    print(f"Wrote {out}")
    print(f"Disable {OLD_ESP_NAME} if still checked; enable {ESP_NAME} after BoV.esm")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
