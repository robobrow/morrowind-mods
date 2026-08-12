#!/usr/bin/env python3
"""Who touches Fighters vs Mages guild door FRMRs."""
from __future__ import annotations

import struct
from pathlib import Path

IDX = Path(r"C:\Games\Steam\steamapps\common\Morrowind\tools\_esp_index.txt")
DATA = Path(r"C:\Games\Steam\steamapps\common\Morrowind\Data Files")

EDITORS = [
    "Morrowind.esm",
    "Patch for Purists.esm",
    "Rise of House Telvanni.esm",
    "MW_Children_1_0.esm",
    "Morrowind Crafting 3.1a.ESP",
    "Morrowind_Crafting_Houses_1_1.esp",
    "It's Just Rum!!.ESP",
    "Tamrielwaterlife.esp",
    "Imperial Employment Office (MD edits).esp",
    "Cutting Room Floor - Missing Persons.esp",
    "Yet Another Guard Diversity - Hlaalu.ESP",
    "OAAB Brother Junipers Twin Lamps.esp",
    "LGNPC_SecretMasters.esp",
    "StMerisRest.ESP",
    "Ashlander Traders Remastered.esp",
    "FTG.esp",
    "The Secret Trading Hub WITHOUT Statue.ESP",
    "The Scent of Suspicion.esp",
    "MOBalmirak3.esp",
    "Balmora Lucewind.ESP",
    "Kado Lucewind GG Well Platform Delete.ESP",
    "Kado Lucewind Balmirak (-4_-3) Delete.ESP",
    "Kado Lucewind Balmirak (-4_-2) West Delete.ESP",
    "Lucewind Balmora Egg Merchant Addon No OLOB.ESP",
    "Dura Gra-Bol's House Reclaimed.ESP",
    "Balmora Bathhouse 1.03.esp",
    "Kado Bathhouse Lucewind Exterior Fix.ESP",
    "Kado Gildergreen Tree Only.ESP",
    "Lucewind Balmora Merchants Addon No OLOB.ESP",
    "Balmora Guilds Expanded.ESP",
    "Balmora Guilds Expanded - Script Fix.esp",
]

FIGHTERS = {32809, 32819}
MAGES = {32811, 41147}


def cell_refs(path: Path):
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
            if cdata and (cdata[0] & 1) == 0 and cdata[1] == -3 and cdata[2] == -2:
                return refs
        i += 16 + sz
    return []


def find(refs, fid):
    for r in refs:
        if (r["f"] & 0xFFFFFF) == fid and (r["f"] >> 24) != 0:
            return r
    return None


def fmt(r):
    if not r:
        return "ABSENT"
    xyz = r["xyz"]
    xs = f"({xyz[0]:.1f},{xyz[1]:.1f},{xyz[2]:.1f})" if xyz else "no-xyz"
    return f"dele={r['d']} {xs}"


def resolve(name: str) -> Path | None:
    idxmap = {}
    for line in IDX.read_text(encoding="utf-8").splitlines():
        k, v = line.split("\t", 1)
        idxmap[k] = Path(v)
    p = idxmap.get(name.lower())
    if p and p.is_file():
        return p
    p2 = DATA / name
    if p2.is_file():
        return p2
    return None


def main():
    for fid in sorted(FIGHTERS | MAGES):
        band = "FIGHTERS" if fid in FIGHTERS else "MAGES"
        print(f"=== {band} {fid} ===")
        for plug in EDITORS:
            path = resolve(plug)
            if not path:
                continue
            r = find(cell_refs(path), fid)
            if r:
                print(f"  {plug}: {fmt(r)}")
        print()


if __name__ == "__main__":
    main()
