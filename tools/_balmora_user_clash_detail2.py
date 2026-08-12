#!/usr/bin/env python3
import struct
from pathlib import Path


def scan(path):
    data = path.read_bytes()
    i = 0
    cells = {}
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
            if cdata and (cdata[0] & 1) == 0:
                cells[(cdata[1], cdata[2])] = refs
        i += 16 + sz
    return cells


def idx(f):
    return f & 0xFFFFFF


def mast(f):
    return f >> 24


def xyzs(xyz):
    if not xyz:
        return "—"
    return f"({xyz[0]:.0f},{xyz[1]:.0f},{xyz[2]:.0f})"


L = scan(Path(r"C:\Games\Morrowind mods\Mods\Lucewind - Balmora\Balmora Lucewind.ESP"))
B = scan(Path(r"C:\Games\Morrowind mods\Mods\Balmirak\MOBalmirak3.esp"))

print("LUC all b_25 in balmora-ish cells:")
for c, refs in sorted(L.items()):
    if not (-5 <= c[0] <= -2 and -4 <= c[1] <= -1):
        continue
    for r in refs:
        if r["n"] and "b_25" in r["n"].lower():
            print(
                f"  {c} mast={mast(r['f'])} idx={idx(r['f'])} dele={r['d']} {r['n']} {xyzs(r['xyz'])}"
            )

print("\nBAL b_25 / bal_02 Nalcarya north (-4,-2) Y>-12000:")
for r in B.get((-4, -2), []):
    if not r["n"]:
        continue
    n = r["n"].lower()
    if "b_25" in n or "bal_02" in n:
        if r["xyz"] is None or r["xyz"][1] > -12000 or r["d"]:
            print(
                f"  mast={mast(r['f'])} idx={idx(r['f'])} dele={r['d']} {r['n']} {xyzs(r['xyz'])}"
            )

print("\nLUC bal_02 / b_25 / windows Nalcarya (-4,-2) Y>-11000:")
for r in L.get((-4, -2), []):
    if not r["n"]:
        continue
    n = r["n"].lower()
    if r["xyz"] and r["xyz"][1] > -11000 and (
        "b_25" in n or "bal_02" in n or "win" in n or "wall" in n or "decall" in n
    ):
        print(
            f"  mast={mast(r['f'])} idx={idx(r['f'])} dele={r['d']} {r['n']} {xyzs(r['xyz'])}"
        )

print("\nHill seam: BAL wall_up_02 + nearby LUC wall_01 (-4,-2)")
for r in B.get((-4, -2), []):
    if r["n"] and "wall_up_02" in r["n"].lower() and r["xyz"]:
        print(f"  BAL wall_up mast={mast(r['f'])} idx={idx(r['f'])} {xyzs(r['xyz'])}")
for r in L.get((-4, -2), []):
    if not r["n"] or not r["xyz"]:
        continue
    x, y, z = r["xyz"]
    if "wall" in r["n"].lower() and -28500 < x < -27000 and -13000 < y < -10500:
        print(
            f"  LUC wall mast={mast(r['f'])} idx={idx(r['f'])} dele={r['d']} {r['n']} {xyzs(r['xyz'])}"
        )
for r in B.get((-4, -2), []):
    if not r["n"] or not r["xyz"]:
        continue
    x, y, z = r["xyz"]
    if "wall_01" in r["n"].lower() and -28500 < x < -27000 and -13000 < y < -10500:
        print(
            f"  BAL wall_01 mast={mast(r['f'])} idx={idx(r['f'])} {xyzs(r['xyz'])}"
        )

print("\nHeddvild: LUC b_14 + steps; BAL steps in (-3,-2)")
bx, by = -23133.0, -13197.0
for r in L.get((-3, -2), []):
    if not r["n"]:
        continue
    n = r["n"].lower()
    if "b_14" in n or "steps_05" in n or "dsteps" in n:
        if r["xyz"]:
            d = ((r["xyz"][0] - bx) ** 2 + (r["xyz"][1] - by) ** 2) ** 0.5
            print(
                f"  LUC dist={d:.0f} mast={mast(r['f'])} idx={idx(r['f'])} dele={r['d']} {r['n']} {xyzs(r['xyz'])}"
            )
        else:
            print(
                f"  LUC mast={mast(r['f'])} idx={idx(r['f'])} dele={r['d']} {r['n']} —"
            )
for r in B.get((-3, -2), []):
    if r["n"] and ("step" in r["n"].lower() or "b_14" in r["n"].lower()):
        print(
            f"  BAL mast={mast(r['f'])} idx={idx(r['f'])} dele={r['d']} {r['n']} {xyzs(r['xyz'])}"
        )

print("\nLUC banners (-3,-2) guild-ish / outfitter:")
for r in L.get((-3, -2), []):
    n = (r["n"] or "").lower()
    if "banner" in n:
        print(
            f"  mast={mast(r['f'])} idx={idx(r['f'])} dele={r['d']} {r['n']} {xyzs(r['xyz'])}"
        )
