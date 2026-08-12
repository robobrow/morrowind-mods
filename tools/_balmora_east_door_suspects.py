#!/usr/bin/env python3
import struct
from pathlib import Path


def refs(path):
    data = path.read_bytes()
    i = 0
    while i + 16 <= len(data):
        rt, sz = data[i : i + 4], struct.unpack_from("<I", data, i + 4)[0]
        body = data[i + 16 : i + 16 + sz]
        if rt == b"CELL":
            j = 0
            cdata = None
            out = []
            while j + 8 <= len(body):
                st = body[j : j + 4]
                ss = struct.unpack_from("<I", body, j + 4)[0]
                p = body[j + 8 : j + 8 + ss]
                if st == b"DATA" and cdata is None and len(p) >= 12:
                    cdata = struct.unpack_from("<Iii", p, 0)
                elif st == b"FRMR" and len(p) >= 4:
                    out.append(
                        {
                            "f": struct.unpack_from("<I", p, 0)[0],
                            "n": None,
                            "xyz": None,
                            "d": False,
                        }
                    )
                elif st == b"NAME" and out and out[-1]["n"] is None:
                    out[-1]["n"] = p.split(b"\x00")[0].decode("latin-1", "replace")
                elif st == b"DATA" and out and out[-1]["xyz"] is None and len(p) >= 12:
                    out[-1]["xyz"] = struct.unpack_from("<fff", p, 0)
                elif st == b"DELE" and out:
                    out[-1]["d"] = True
                j += 8 + ss
            if cdata and (cdata[0] & 1) == 0 and cdata[1] == -3 and cdata[2] == -2:
                return out
        i += 16 + sz
    return []


def show(label, path, xmin=-21000):
    print("===", label, "===")
    for r in refs(Path(path)):
        if r["d"] or not r["xyz"]:
            continue
        x, y, z = r["xyz"]
        if x <= xmin:
            continue
        n = (r["n"] or "").lower()
        if any(
            k in n
            for k in (
                "door",
                "step",
                "b_1",
                "b_2",
                "wall",
                "buttress",
                "guild",
                "banner",
                "sign",
            )
        ):
            print(f"  ({x:.0f},{y:.0f},{z:.0f}) {r['n']}")


show(
    "Bathhouse",
    r"C:\Games\Morrowind mods\Mods\Balmora - Bathhouse - Revisited\Balmora Bathhouse 1.03.esp",
)
show(
    "Merchants addon",
    r"C:\Games\Morrowind mods\Mods\Lucewind - Balmora Merchants Addon No OLOB\Lucewind Balmora Merchants Addon No OLOB.ESP",
)
show(
    "FTG",
    r"C:\Games\Morrowind mods\Mods\Fives toes guild\FTG.esp",
)
show(
    "Guilds Expanded exterior?",
    r"C:\Games\Morrowind mods\Mods\Balmora Guilds Expanded\Balmora Guilds Expanded.ESP",
)
# guild balcony from lucewind
print("\nLucewind rp_guilds_balcony + guild signs:")
for r in refs(
    Path(r"C:\Games\Morrowind mods\Mods\Lucewind - Balmora\Balmora Lucewind.ESP")
):
    n = (r["n"] or "").lower()
    if "guild" in n or "rp_guild" in n:
        xyz = r["xyz"]
        xs = f"({xyz[0]:.0f},{xyz[1]:.0f},{xyz[2]:.0f})" if xyz else "—"
        print(f"  dele={r['d']} {r['n']} {xs}")
