#!/usr/bin/env python3
"""Patch MMH Narsis chest: replace obsolete Wares list T_Mw_Random_WeaponsEnchantLvl1."""
from __future__ import annotations

import struct
import sys
from pathlib import Path

SOURCE = Path(
    r"C:\Games\Morrowind mods\Mods\Magical Mainland Homes\Magical Mainland Homes v3.1.ESP"
)
OUT_DIR = Path(r"C:\Games\Morrowind mods\Mods\Kado Narsis Chest Wares Fix (Magical Mainland Homes)")
PATCH_ESP = "Kado Narsis Chest Wares Fix (Magical Mainland Homes).ESP"
OLD = b"T_Mw_Random_WeaponsEnchantLvl1"
NEW = b"T_Mw_Random_WeaponsGlassEnchant"


def parse_masters(header_data: bytes) -> list[str]:
    masters: list[str] = []
    pos = 0
    while pos + 8 <= len(header_data):
        sub = header_data[pos : pos + 4]
        sz = struct.unpack_from("<I", header_data, pos + 4)[0] or 1
        payload = header_data[pos + 8 : pos + 8 + sz]
        if sub == b"MAST":
            masters.append(payload.split(b"\x00")[0].decode("latin-1"))
        pos += 8 + sz
    return masters


def patch_cont_recbuf(recbuf: bytes) -> bytes | None:
    if b"MaHo_NarsisT_Chest" not in recbuf or OLD not in recbuf:
        return None
    out = bytearray()
    pos = 0
    changed = False
    while pos + 8 <= len(recbuf):
        sub = recbuf[pos : pos + 4]
        sz = struct.unpack_from("<I", recbuf, pos + 4)[0] or 1
        payload = recbuf[pos + 8 : pos + 8 + sz]
        if sub == b"NPCO" and OLD in payload:
            count = struct.unpack_from("<I", payload, 0)[0]
            new_payload = struct.pack("<I", count) + NEW + b"\x00"
            out += sub + struct.pack("<I", len(new_payload)) + new_payload
            changed = True
        else:
            out += recbuf[pos : pos + 8 + sz]
        pos += 8 + sz
    return bytes(out) if changed else None


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE
    if not src.is_file():
        print(f"Source not found: {src}")
        return 1

    data = src.read_bytes()
    if data[:4] != b"TES3":
        print("Not a TES3 plugin")
        return 1

    hdr_size = struct.unpack_from("<I", data, 4)[0]
    header_data = data[16 : 16 + hdr_size]
    masters = parse_masters(header_data)
    if src.name not in masters:
        masters.append(src.name)

    modified: list[tuple[bytes, int, bytes]] = []
    pos = 16 + hdr_size
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rlen = struct.unpack_from("<I", data, pos + 4)[0]
        rflags = struct.unpack_from("<I", data, pos + 12)[0]
        recbuf = data[pos + 16 : pos + 16 + rlen]
        if len(recbuf) != rlen:
            break
        if rtype == b"CONT":
            patched = patch_cont_recbuf(recbuf)
            if patched:
                modified.append((rtype, rflags, patched))
        pos += 16 + rlen

    if not modified:
        print("MaHo_NarsisT_Chest with T_Mw_Random_WeaponsEnchantLvl1 not found.")
        return 1

    out_hedr = b""
    p = 0
    while p + 8 <= len(header_data):
        sub = header_data[p : p + 4]
        sz = struct.unpack_from("<I", header_data, p + 4)[0] or 1
        payload = header_data[p + 8 : p + 8 + sz]
        if sub == b"HEDR":
            out_hedr += sub + struct.pack("<I", sz) + payload
            break
        p += 8 + sz
    for m in masters:
        mb = m.encode("latin-1") + b"\x00"
        out_hedr += b"MAST" + struct.pack("<I", len(mb)) + mb
        out_hedr += b"DATA" + struct.pack("<I", 8) + (b"\x00" * 8)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / PATCH_ESP
    with out_path.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(out_hedr)))
        f.write(struct.pack("<I", 0))
        f.write(struct.pack("<I", 0))
        f.write(out_hedr)
        for rtype, rflags, recbuf in modified:
            f.write(rtype)
            f.write(struct.pack("<I", len(recbuf)))
            f.write(struct.pack("<I", 0))
            f.write(struct.pack("<I", rflags))
            f.write(recbuf)

    readme = OUT_DIR / "README.txt"
    readme.write_text(
        "Kado Narsis Chest Wares Fix (Magical Mainland Homes)\n"
        "================================\n\n"
        "Magical Mainland Homes v3.1 references T_Mw_Random_WeaponsEnchantLvl1\n"
        "in MaHo_NarsisT_Chest; that leveled list no longer exists in Wares 2.x.\n\n"
        f"Replaced with {NEW.decode()} (Tamriel_Data).\n\n"
        "Load after Magical Mainland Homes v3.1.ESP.\n",
        encoding="utf-8",
    )
    print(f"Wrote {out_path} ({len(modified)} CONT record(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
