#!/usr/bin/env python3
"""Moon Sugar Madness (Alternate Entrance) — Balmora arrival fix.

Single ESP (record overrides only — no cell DELEs; those CTD/warn like Arrille patch):
- NPC override: drop 1star_buyer_01 base_anim MODL (BB/BC-safe skeleton)
- CREA override: 1star_guar_pack -> vanilla r\\Guar.nif (missing Guar_withpack.NIF)

Master: Moon Sugar Madness (Alternate Entrance).ESP

Run: python tools/kado_moon_sugar_balmora_patch.py
"""
from __future__ import annotations

import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"
MSM_DIR = MODS / "Moon Sugar Madness"
MSM_MASTER = "Moon Sugar Madness (Alternate Entrance).ESP"
MSM_ESP = MSM_DIR / MSM_MASTER

PATCH_MOD = MODS / "Kado Moon Sugar Balmora Arrival Fix"
PATCH_ESP = "Kado Moon Sugar Balmora Fix.ESP"
OLD_CONFIRM = PATCH_MOD / "Kado Moon Sugar Balmora Confirm.ESP"

MASTERS = ["Morrowind.esm", MSM_MASTER]


def pack_sub(stype: bytes, payload: bytes) -> bytes:
    return stype + struct.pack("<I", len(payload)) + payload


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
    if name == MSM_MASTER and MSM_ESP.is_file():
        return MSM_ESP
    for p in (DATA / name, MODS / name):
        if p.is_file():
            return p
    hit = next(MODS.rglob(name), None)
    if hit and hit.is_file():
        return hit
    raise FileNotFoundError(name)


def build_header(masters: list[str], n_records: int, description: str) -> bytes:
    out = build_hedr(description, n_records)
    for name in masters:
        mb = name.encode("latin-1") + b"\x00"
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack("<Q", resolve_master_path(name).stat().st_size)
    return out


def iter_subrecords(body: bytes):
    pos = 0
    while pos + 8 <= len(body):
        stype = body[pos : pos + 4]
        sz = struct.unpack_from("<I", body, pos + 4)[0]
        payload = body[pos + 8 : pos + 8 + sz]
        yield stype, payload
        pos += 8 + sz


def rebuild_body(pairs: list[tuple[bytes, bytes]]) -> bytes:
    out = bytearray()
    for stype, payload in pairs:
        out += pack_sub(stype, payload)
    return bytes(out)


def extract_raw_record(esp: Path, rectype: str, record_id: str) -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "rec.raw"
        subprocess.run(
            [
                str(ROOT / "tes3cmd.exe"),
                "dump",
                "--raw-with-header",
                str(raw),
                "--type",
                rectype,
                "--id",
                record_id,
                str(esp),
            ],
            cwd=str(ROOT),
            check=True,
            capture_output=True,
            text=True,
        )
        data = raw.read_bytes()
    hdr_size = struct.unpack_from("<I", data, 4)[0]
    pos = 16 + hdr_size
    want = (rectype.upper() + "_").encode("latin-1")[:4]
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rsize = struct.unpack_from("<I", data, pos + 4)[0]
        block = data[pos : pos + 16 + rsize]
        if rtype == want:
            body = block[16 : 16 + rsize]
            name_pos = body.find(b"NAME") + 8 if b"NAME" in body else -1
            if name_pos > 7:
                nul = body.find(b"\x00", name_pos)
                rid = body[name_pos:nul].decode("latin-1")
                if rid.lower() == record_id.lower():
                    return block
        pos += 16 + rsize
    raise RuntimeError(f"{record_id} not found in {esp.name}")


def strip_subrecord(record: bytes, drop_type: bytes) -> bytes:
    rtype = record[0:4]
    rsize = struct.unpack_from("<I", record, 4)[0]
    rflags = struct.unpack_from("<I", record, 12)[0]
    body = record[16 : 16 + rsize]
    kept = [(t, p) for t, p in iter_subrecords(body) if t != drop_type]
    new_body = rebuild_body(kept)
    return rtype + struct.pack("<I", len(new_body)) + struct.pack("<II", 0, rflags) + new_body


def replace_modl(record: bytes, new_path: str | bytes) -> bytes:
    modl_payload = new_path if isinstance(new_path, bytes) else new_path.encode("latin-1")
    if not modl_payload.endswith(b"\x00"):
        modl_payload += b"\x00"
    rtype = record[0:4]
    rsize = struct.unpack_from("<I", record, 4)[0]
    rflags = struct.unpack_from("<I", record, 12)[0]
    body = record[16 : 16 + rsize]
    kept: list[tuple[bytes, bytes]] = []
    replaced = False
    for stype, payload in iter_subrecords(body):
        if stype == b"MODL":
            kept.append((stype, modl_payload))
            replaced = True
        else:
            kept.append((stype, payload))
    if not replaced:
        raise RuntimeError("MODL subrecord missing")
    new_body = rebuild_body(kept)
    return rtype + struct.pack("<I", len(new_body)) + struct.pack("<II", 0, rflags) + new_body


def write_plugin(path: Path, header: bytes, records: list[bytes]) -> None:
    with path.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<I", 0))
        f.write(struct.pack("<I", 0))
        f.write(header)
        for rec in records:
            f.write(rec)


def verify_esp(path: Path) -> None:
    subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--head", str(path)],
        cwd=str(ROOT),
        check=True,
        capture_output=True,
        text=True,
    )


def build_patch(msm: Path) -> Path:
    buyer = strip_subrecord(extract_raw_record(msm, "NPC", "1star_buyer_01"), b"MODL")
    guar = replace_modl(extract_raw_record(msm, "CREA", "1star_guar_pack"), b"r\\Guar.nif")
    records = [buyer, guar]
    desc = (
        "MSM Alternate Entrance: fix Balmora arrival CTD "
        "(buyer skeleton strip + vanilla guar mesh; no cell DELE)."
    )
    header = build_header(MASTERS, len(records), desc)
    out = PATCH_MOD / PATCH_ESP
    write_plugin(out, header, records)
    verify_esp(out)
    return out


def ensure_meta() -> None:
    meta = PATCH_MOD / "meta.ini"
    if meta.exists():
        return
    meta.write_text(
        "[General]\n"
        "gameName=Morrowind\n"
        "modid=0\n"
        "version=d2026.7.12\n"
        "newestVersion=\n"
        "category=0\n"
        "nexusFileStatus=1\n"
        "repository=Local\n",
        encoding="utf-8",
    )


def main() -> int:
    if not MSM_ESP.is_file():
        raise FileNotFoundError(MSM_ESP)
    PATCH_MOD.mkdir(parents=True, exist_ok=True)
    if OLD_CONFIRM.is_file():
        OLD_CONFIRM.unlink()
        print(f"Removed obsolete {OLD_CONFIRM.name}")
    out = build_patch(MSM_ESP)
    ensure_meta()
    print(f"Wrote {out} ({out.stat().st_size} bytes)")
    print(f"  Master: {MSM_MASTER}")
    print(f"  Load AFTER {MSM_MASTER}")
    print("  Confirm test: disable this ESP only — if Balmora CTDs again, fix is targeting the right issue.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
