#!/usr/bin/env python3
"""Vanilla vs Lucewind guild doors (include mast 0 in ESM)."""
from __future__ import annotations

import struct
from pathlib import Path

VAN = Path(r"C:\Games\Steam\steamapps\common\Morrowind\Data Files\Morrowind.esm")
LUC = Path(r"C:\Games\Morrowind mods\Mods\Lucewind - Balmora\Balmora Lucewind.ESP")
BAL = Path(r"C:\Games\Morrowind mods\Mods\Balmirak\MOBalmirak3.esp")
BGE = Path(r"C:\Games\Morrowind mods\Mods\Balmora Guilds Expanded\Balmora Guilds Expanded.ESP")
IDS = {32809, 32819, 32811, 41147}


def cell_refs(path: Path, cx=-3, cy=-2):
    data = path.read_bytes()
    i = 0
    while i + 16 <= len(data):
        rt, sz = data[i : i + 4], struct.unpack_from("<I", data, i + 4)[0]
        body = data[i + 16 : i + 16 + sz]
        if rt == b"CELL":
            j = 0
            cdata = None
            refs = []
            while j + 8 <= len(body):
                st = body[j : j + 4]
                ss = struct.unpack_from("<I", body, j + 4)[0]
                p = body[j + 8 : j + 8 + ss]
                if st == b"DATA" and cdata is None and len(p) >= 12:
                    cdata = struct.unpack_from("<Iii", p, 0)
                elif st == b"FRMR" and len(p) >= 4:
                    refs.append(
                        {
                            "f": struct.unpack_from("<I", p, 0)[0],
                            "n": None,
                            "xyz": None,
                            "d": False,
                            "dnam": None,
                        }
                    )
                elif st == b"NAME" and refs and refs[-1]["n"] is None:
                    refs[-1]["n"] = p.split(b"\x00")[0].decode("latin-1", "replace")
                elif st == b"DATA" and refs and refs[-1]["xyz"] is None and len(p) >= 12:
                    refs[-1]["xyz"] = struct.unpack_from("<fff", p, 0)
                elif st == b"DNAM" and refs:
                    refs[-1]["dnam"] = p.split(b"\x00")[0].decode("latin-1", "replace")
                elif st == b"DELE" and refs:
                    refs[-1]["d"] = True
                j += 8 + ss
            if cdata and (cdata[0] & 1) == 0 and cdata[1] == cx and cdata[2] == cy:
                return refs
        i += 16 + sz
    return []


def find_any(refs, fid):
    for r in refs:
        if (r["f"] & 0xFFFFFF) == fid:
            return r
    return None


def show(label, path):
    print(f"\n=== {label} ===")
    refs = cell_refs(path) if path.suffix.lower() != ".esp" or "Guilds" not in path.name else []
    if "Guilds Expanded" in path.name:
        # interiors only check for door markers
        data = path.read_bytes()
        i = 0
        while i + 16 <= len(data):
            rt, sz = data[i : i + 4], struct.unpack_from("<I", data, i + 4)[0]
            body = data[i + 16 : i + 16 + sz]
            if rt == b"CELL":
                name = None
                j = 0
                while j + 8 <= len(body):
                    st = body[j : j + 4]
                    ss = struct.unpack_from("<I", body, j + 4)[0]
                    p = body[j + 8 : j + 8 + ss]
                    if st == b"NAME" and name is None:
                        name = p.split(b"\x00")[0].decode("latin-1", "replace")
                        break
                    j += 8 + ss
                if name and "guild" in name.lower():
                    print(f"  interior cell: {name}")
            i += 16 + sz
        return
    for fid in sorted(IDS):
        r = find_any(refs, fid)
        if not r:
            print(f"  {fid}: ABSENT")
            continue
        xyz = r["xyz"]
        xs = f"({xyz[0]:.1f},{xyz[1]:.1f},{xyz[2]:.1f})" if xyz else "no-xyz"
        print(
            f"  {fid}: mast={r['f']>>24} dele={r['d']} {xs} "
            f"name={r['n']} dest={r['dnam']}"
        )


show("Vanilla MW.esm", VAN)
show("Lucewind", LUC)
show("Balmirak", BAL)

# Balmirak locals near fighters door
print("\n=== Balmirak locals near Fighters door (-21913,-13741) ===")
fx, fy = -21913.0, -13741.0
for r in cell_refs(BAL):
    if r["d"] or not r["xyz"]:
        continue
    d = ((r["xyz"][0] - fx) ** 2 + (r["xyz"][1] - fy) ** 2) ** 0.5
    if d < 1200:
        print(
            f"  d={d:.0f} idx={r['f']&0xFFFFFF} {r['n']} "
            f"({r['xyz'][0]:.0f},{r['xyz'][1]:.0f},{r['xyz'][2]:.0f})"
        )

print("\n=== Lucewind rp_guilds_balcony + signs ===")
for r in cell_refs(LUC):
    n = (r["n"] or "").lower()
    if "guild" in n:
        xyz = r["xyz"]
        xs = f"({xyz[0]:.0f},{xyz[1]:.0f},{xyz[2]:.0f})" if xyz else "—"
        print(f"  {r['n']} {xs}")

show("Guilds Expanded (cells)", BGE)
