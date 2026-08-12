#!/usr/bin/env python3
"""Dump Kawaiijiit ESP contents for comparison."""
from __future__ import annotations

import struct
from pathlib import Path

ROOT = Path(r"C:\Games\Morrowind mods\Mods\Kawaiijiit - A Khajiit Encutification Mod")


def iter_records(data: bytes):
    off = 16
    while off + 8 <= len(data):
        rec = data[off : off + 4]
        size = struct.unpack("<I", data[off + 4 : off + 8])[0]
        off += 8
        body = data[off : off + size]
        off += size
        yield rec, body


def sub_name(body: bytes) -> str | None:
    boff = 0
    while boff + 6 <= len(body):
        sub = body[boff : boff + 4]
        slen = struct.unpack("<H", body[boff + 4 : boff + 6])[0]
        boff += 6
        subdata = body[boff : boff + slen]
        boff += slen
        if sub == b"NAME":
            return subdata.split(b"\x00")[0].decode("latin-1", "replace")
    return None


def dump_esp(path: Path) -> None:
    data = path.read_bytes()
    print(f"\n{'=' * 60}\n{path.name} ({len(data)} bytes)\n{'=' * 60}")
    masters: list[str] = []
    records: list[tuple[str, str]] = []
    for rec, body in iter_records(data):
        if rec == b"MAST":
            masters.append(body.split(b"\x00")[0].decode("latin-1", "replace"))
        elif rec == b"HEDR":
            continue
        else:
            t = rec.decode("ascii", "replace")
            name = sub_name(body) or "(no NAME)"
            records.append((t, name))
    print("Masters:", masters or ["(none)"])
    if not records:
        print("Records: (none — likely mesh/texture path activator only)")
        return
    print(f"Records ({len(records)}):")
    for t, name in records:
        print(f"  {t:6}  {name}")


def main() -> None:
    esps = sorted(ROOT.glob("*.ESP")) + sorted(ROOT.glob("*.esp"))
    for esp in esps:
        dump_esp(esp)

    mesh_root = ROOT / "Meshes"
    if mesh_root.exists():
        nifs = list(mesh_root.rglob("*.nif")) + list(mesh_root.rglob("*.NIF"))
        print(f"\nMesh files in mod: {len(nifs)}")
        for n in sorted(nifs)[:20]:
            print(" ", n.relative_to(ROOT))
        if len(nifs) > 20:
            print(f"  ... and {len(nifs) - 20} more")


if __name__ == "__main__":
    main()
