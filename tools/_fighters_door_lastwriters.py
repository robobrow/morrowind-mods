#!/usr/bin/env python3
import struct
from pathlib import Path


def cell_refs(path, cx=-3, cy=-2):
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


idxmap = {}
for line in Path(
    r"C:\Games\Steam\steamapps\common\Morrowind\tools\_esp_index.txt"
).read_text(encoding="utf-8").splitlines():
    k, v = line.split("\t", 1)
    idxmap[k] = Path(v)

lo = [
    ln.strip()
    for ln in Path(
        r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
    )
    .read_text(encoding="utf-8")
    .splitlines()
    if ln.strip() and not ln.startswith("#")
]

want = {32809, 32819, 41146, 41147, 32811, 32807, 32806, 8111}
for fid in sorted(want):
    last = None
    for i, plug in enumerate(lo):
        path = idxmap.get(plug.lower())
        if not path or not path.is_file():
            continue
        for r in cell_refs(path):
            if (r["f"] & 0xFFFFFF) == fid and (r["f"] >> 24) != 0:
                last = (i, plug, r)
    if last:
        r = last[2]
        xyz = r["xyz"]
        xs = f"({xyz[0]:.0f},{xyz[1]:.0f},{xyz[2]:.0f})" if xyz else "—"
        print(
            f"idx={fid} last=#{last[0]} {last[1]} dele={r['d']} name={r['n']} xyz={xs}"
        )
    else:
        print(f"idx={fid} NOT FOUND")
