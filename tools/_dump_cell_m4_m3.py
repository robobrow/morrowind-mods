#!/usr/bin/env python3
import struct
from pathlib import Path

BAL = Path(r"C:\Games\Morrowind mods\Mods\Balmirak\MOBalmirak3.esp")
LUC = Path(r"C:\Games\Morrowind mods\Mods\Lucewind - Balmora\Balmora Lucewind.ESP")


def read_records(path):
    data = path.read_bytes()
    i = 0
    n = len(data)
    while i + 16 <= n:
        rtype = data[i : i + 4]
        size = struct.unpack_from("<I", data, i + 4)[0]
        yield rtype, data[i + 16 : i + 16 + size]
        i += 16 + size


def parse_subs(body):
    i = 0
    while i + 8 <= len(body):
        st = body[i : i + 4]
        ss = struct.unpack_from("<I", body, i + 4)[0]
        yield st, body[i + 8 : i + 8 + ss]
        i += 8 + ss


def zstr(b):
    return b.split(b"\x00", 1)[0].decode("latin-1", "replace")


def mast(f):
    return f >> 24


def idx(f):
    return f & 0xFFFFFF


def cells(path, want):
    out = []
    for rtype, body in read_records(path):
        if rtype != b"CELL":
            continue
        name = None
        data = None
        refs = []
        for st, p in parse_subs(body):
            if st == b"NAME" and name is None:
                name = zstr(p)
            elif st == b"DATA" and data is None and len(p) >= 12:
                flags, cx, cy = struct.unpack_from("<Iii", p, 0)
                data = (flags, cx, cy)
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
        if not data:
            continue
        flags, cx, cy = data
        if (flags & 1) == 0 and (cx, cy) == want:
            out.append((name, refs))
    return out


print("Cell (-4,-3) world: X [-32768,-24576)  Y [-24576,-16384)")
print("Cell (-4,-2) world: X [-32768,-24576)  Y [-16384,-8192)  <- Brevur / west plaza")
print("Cell (-3,-2) world: X [-24576,-16384) Y [-16384,-8192)  <- main Balmora")
print()

for label, path in [("LUCEWIND", LUC), ("BALMIRAK", BAL)]:
    for name, refs in cells(path, (-4, -3)):
        print(f"=== {label} CELL {name!r} refs={len(refs)} ===")
        for r in refs:
            print(
                f"  mast={mast(r['frmr'])} idx={idx(r['frmr'])} dele={r['dele']} "
                f"{r['name']} xyz={r['xyz']}"
            )
        print()

_, refs = cells(BAL, (-4, -3))[0]
bridges = [
    r
    for r in refs
    if r["name"] and "bridge" in r["name"].lower() and not r["dele"]
]
flora = [
    r
    for r in refs
    if r["name"]
    and ("flora" in r["name"].lower() or "tree" in r["name"].lower())
    and not r["dele"]
    and r["xyz"]
]
print(f"BAL bridges in (-4,-3): {len(bridges)}")
for r in bridges[:20]:
    print(f"  {r['name']} xyz={r['xyz']}")
print(f"BAL flora/tree with xyz: {len(flora)}")
if flora:
    xs = [r["xyz"][0] for r in flora]
    ys = [r["xyz"][1] for r in flora]
    print(f"  flora X {min(xs):.0f}..{max(xs):.0f}  Y {min(ys):.0f}..{max(ys):.0f}")
canals = [
    r
    for r in refs
    if r["name"] and "canal" in r["name"].lower() and r["xyz"] and not r["dele"]
]
if canals:
    xs = [r["xyz"][0] for r in canals]
    ys = [r["xyz"][1] for r in canals]
    print(
        f"BAL canal pieces: {len(canals)} X {min(xs):.0f}..{max(xs):.0f} "
        f"Y {min(ys):.0f}..{max(ys):.0f}"
    )
