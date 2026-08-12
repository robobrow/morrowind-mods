#!/usr/bin/env python3
"""Find Fighters guild exterior door refs near Lucewind guild sign."""
from __future__ import annotations

import struct
from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")
LUC = MODS / "Lucewind - Balmora" / "Balmora Lucewind.ESP"
LO = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
)
IDX = Path(r"C:\Games\Steam\steamapps\common\Morrowind\tools\_esp_index.txt")


def read_records(path: Path):
    data = path.read_bytes()
    i = 0
    while i + 16 <= len(data):
        rtype = data[i : i + 4]
        size = struct.unpack_from("<I", data, i + 4)[0]
        yield rtype, data[i + 16 : i + 16 + size]
        i += 16 + size


def parse_subs(body: bytes):
    i = 0
    while i + 8 <= len(body):
        st = body[i : i + 4]
        ss = struct.unpack_from("<I", body, i + 4)[0]
        yield st, body[i + 8 : i + 8 + ss]
        i += 8 + ss


def zstr(b: bytes) -> str:
    return b.split(b"\x00", 1)[0].decode("latin-1", "replace")


def cell_refs(path: Path, cx=-3, cy=-2):
    for rtype, body in read_records(path):
        if rtype != b"CELL":
            continue
        data = None
        refs = []
        for st, p in parse_subs(body):
            if st == b"DATA" and data is None and len(p) >= 12:
                data = struct.unpack_from("<Iii", p, 0)
            elif st == b"FRMR" and len(p) >= 4:
                refs.append(
                    {
                        "frmr": struct.unpack_from("<I", p, 0)[0],
                        "name": None,
                        "xyz": None,
                        "dele": False,
                    }
                )
            elif st == b"NAME" and refs and refs[-1]["name"] is None:
                refs[-1]["name"] = zstr(p)
            elif st == b"DATA" and refs and refs[-1]["xyz"] is None and len(p) >= 12:
                refs[-1]["xyz"] = struct.unpack_from("<fff", p, 0)
            elif st == b"DELE" and refs:
                refs[-1]["dele"] = True
        if data and (data[0] & 1) == 0 and data[1] == cx and data[2] == cy:
            return refs
    return []


def main():
    # Guild fighters sign
    gx, gy = -22289.0, -13640.0
    luc = cell_refs(LUC)
    print("Lucewind doors within 2500u of Fighters guild sign:")
    doors = []
    for r in luc:
        if r["dele"] or not r["xyz"] or not r["name"]:
            continue
        if "door" not in r["name"].lower():
            continue
        d = ((r["xyz"][0] - gx) ** 2 + (r["xyz"][1] - gy) ** 2) ** 0.5
        if d < 2500:
            doors.append((d, r))
            print(
                f"  dist={d:.0f} mast={r['frmr']>>24} idx={r['frmr']&0xFFFFFF} "
                f"{r['name']} ({r['xyz'][0]:.0f},{r['xyz'][1]:.0f},{r['xyz'][2]:.0f})"
            )

    # Also mages sign area
    mx, my = -22288.0, -14156.0
    print("\nLucewind doors within 2500u of Mages guild sign:")
    for r in luc:
        if r["dele"] or not r["xyz"] or not r["name"]:
            continue
        if "door" not in r["name"].lower():
            continue
        d = ((r["xyz"][0] - mx) ** 2 + (r["xyz"][1] - my) ** 2) ** 0.5
        if d < 2500:
            print(
                f"  dist={d:.0f} mast={r['frmr']>>24} idx={r['frmr']&0xFFFFFF} "
                f"{r['name']} ({r['xyz'][0]:.0f},{r['xyz'][1]:.0f},{r['xyz'][2]:.0f})"
            )

    # index esp paths
    idxmap = {}
    for line in IDX.read_text(encoding="utf-8").splitlines():
        k, v = line.split("\t", 1)
        idxmap[k] = Path(v)

    lo = [
        ln.strip()
        for ln in LO.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]

    # last writers for doors near fighters
    print("\nLast writers for Fighters-nearby master doors:")
    for d, r in sorted(doors):
        if (r["frmr"] >> 24) == 0:
            continue
        fid = r["frmr"] & 0xFFFFFF
        last = None
        for i, plug in enumerate(lo):
            path = idxmap.get(plug.lower())
            if not path or not path.is_file():
                continue
            refs = cell_refs(path)
            for rr in refs:
                if (rr["frmr"] & 0xFFFFFF) == fid and (rr["frmr"] >> 24) != 0:
                    last = (i, plug, rr)
        if last:
            xyz = last[2]["xyz"]
            xs = f"({xyz[0]:.0f},{xyz[1]:.0f},{xyz[2]:.0f})" if xyz else "—"
            print(
                f"  idx={fid} {r['name']} last=#{last[0]} {last[1]} "
                f"dele={last[2]['dele']} xyz={xs}"
            )


if __name__ == "__main__":
    main()
