#!/usr/bin/env python3
"""All LO writers for Mages vs Fighters nearby doors; compare vanilla vs Lucewind."""
from __future__ import annotations

import struct
from pathlib import Path

IDX = Path(r"C:\Games\Steam\steamapps\common\Morrowind\tools\_esp_index.txt")
LO = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
)
VANILLA = Path(r"C:\Games\Steam\steamapps\common\Morrowind\Data Files\Morrowind.esm")
LUCE = Path(r"C:\Games\Morrowind mods\Mods\Lucewind - Balmora\Balmora Lucewind.ESP")

# Closest to signs from prior audit
FIGHTERS = {32809, 32819}  # (-21913,-13741)
MAGES = {32811, 41147}  # (-21913,-14045)


def cell_refs(path: Path, cx=-3, cy=-2):
    try:
        data = path.read_bytes()
    except OSError:
        return []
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
                        }
                    )
                elif st == b"NAME" and refs and refs[-1]["n"] is None:
                    refs[-1]["n"] = p.split(b"\x00")[0].decode("latin-1", "replace")
                elif st == b"DATA" and refs and refs[-1]["xyz"] is None and len(p) >= 12:
                    refs[-1]["xyz"] = struct.unpack_from("<fff", p, 0)
                elif st == b"DELE" and refs:
                    refs[-1]["d"] = True
                j += 8 + ss
            if cdata and (cdata[0] & 1) == 0 and cdata[1] == cx and cdata[2] == cy:
                return refs
        i += 16 + sz
    return []


def find_idx(refs, fid):
    for r in refs:
        if (r["f"] & 0xFFFFFF) == fid and (r["f"] >> 24) != 0:
            return r
    return None


def fmt(r):
    if not r:
        return "ABSENT"
    xyz = r["xyz"]
    xs = f"({xyz[0]:.1f},{xyz[1]:.1f},{xyz[2]:.1f})" if xyz else "no-xyz"
    return f"dele={r['d']} {xs} name={r['n']}"


def main():
    idxmap = {}
    for line in IDX.read_text(encoding="utf-8").splitlines():
        k, v = line.split("\t", 1)
        idxmap[k] = Path(v)

    lo = [
        ln.strip()
        for ln in LO.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]

    want = sorted(FIGHTERS | MAGES)
    print("Vanilla vs Lucewind positions:")
    vrefs = cell_refs(VANILLA)
    lrefs = cell_refs(LUCE)
    for fid in want:
        band = "FIGHTERS" if fid in FIGHTERS else "MAGES"
        print(f"  [{band}] {fid}")
        print(f"    vanilla:  {fmt(find_idx(vrefs, fid))}")
        print(f"    lucewind: {fmt(find_idx(lrefs, fid))}")

    print("\nAll LO plugins that touch these FRMRs:")
    for fid in want:
        band = "FIGHTERS" if fid in FIGHTERS else "MAGES"
        print(f"\n  === {band} idx={fid} ===")
        for i, plug in enumerate(lo):
            path = idxmap.get(plug.lower())
            if not path or not path.is_file():
                continue
            # skip huge masters except MW
            if path.suffix.lower() == ".esm" and plug.lower() not in (
                "morrowind.esm",
                "tribunal.esm",
                "bloodmoon.esm",
                "patch for purists.esm",
            ):
                # still check small ones; skip TR etc for speed? Better check all that edit -3,-2 from prior list
                pass
            r = find_idx(cell_refs(path), fid)
            if r:
                print(f"    #{i:3d} {plug}: {fmt(r)}")


if __name__ == "__main__":
    main()
