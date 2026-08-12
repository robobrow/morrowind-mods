#!/usr/bin/env python3
"""(-3,-2) Heddvild / Clagius / east-of-GG guild door editors."""
from __future__ import annotations

import struct
from collections import defaultdict
from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")
ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
PROFILE_LO = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
)
CX, CY = -3, -2

# Plaza / GG rough: Odai ~ -20000; west Heddvild/Clagius < -21000; east guilds > -20000
GG_X = -21000  # west of this = Heddvild/Clagius band; east = guilds / canal

_IDX: dict[str, Path] | None = None


def _esp_index() -> dict[str, Path]:
    global _IDX
    if _IDX is not None:
        return _IDX
    _IDX = {}
    idxp = ROOT / "tools" / "_esp_index.txt"
    if idxp.is_file():
        for line in idxp.read_text(encoding="utf-8").splitlines():
            if "\t" not in line:
                continue
            k, v = line.split("\t", 1)
            _IDX[k] = Path(v)
    return _IDX


def find_esp(name: str) -> Path | None:
    return _esp_index().get(name.lower())


def read_records(path: Path):
    data = path.read_bytes()
    i = 0
    n = len(data)
    while i + 16 <= n:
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


def cell_refs(path: Path):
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
        if data and (data[0] & 1) == 0 and data[1] == CX and data[2] == CY:
            return refs
    return None


def mast(f):
    return f >> 24


def idx(f):
    return f & 0xFFFFFF


def interesting(name: str) -> bool:
    n = (name or "").lower()
    keys = (
        "door",
        "step",
        "dstep",
        "b_14",
        "b_21",
        "b_27",
        "b_15",
        "b_16",
        "b_18",
        "b_25",
        "guild",
        "banner",
        "clagius",
        "hedd",
        "trapdoor",
        "hlaalu_loaddoor",
        "hlaal_loaddoor",
        "wall",
        "buttress",
        "bal_",
        "win",
    )
    return any(k in n for k in keys)


def main():
    lo = [
        ln.strip()
        for ln in PROFILE_LO.read_text(encoding="utf-8", errors="replace").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]

    print(f"Scanning load order for CELL (-3,-2) editors ({len(lo)} plugins)...\n")
    editors = []
    for i, plug in enumerate(lo):
        path = find_esp(plug)
        if not path:
            continue
        refs = cell_refs(path)
        if refs is None:
            continue
        n = len(refs)
        locals_ = sum(1 for r in refs if mast(r["frmr"]) == 0 and not r["dele"])
        mast_e = sum(1 for r in refs if mast(r["frmr"]) != 0 and not r["dele"])
        dele = sum(1 for r in refs if r["dele"])
        editors.append((i, plug, path, n, locals_, mast_e, dele, refs))

    print(f"Plugins that edit (-3,-2): {len(editors)}\n")
    print(f"{'#':>4} {'refs':>5} {'loc':>4} {'mast':>4} {'dele':>4}  plugin")
    for i, plug, path, n, loc, me, de, _ in editors:
        print(f"{i:4d} {n:5d} {loc:4d} {me:4d} {de:4d}  {plug}")

    # Focus plugins of interest
    focus_names = {
        "MOBalmirak3.esp",
        "Balmora Lucewind.ESP",
        "Balmora Bathhouse 1.03.esp",
        "Kado Bathhouse Clean.ESP",
        "Balmora Guilds Expanded.esp",
        "Guilds Expanded.esp",
    }

    print("\n==== BALMIRAK all refs in (-3,-2) ====")
    for i, plug, path, n, loc, me, de, refs in editors:
        if "balmirak" not in plug.lower() and "MOBalmirak" not in plug:
            continue
        for r in refs:
            xyz = r["xyz"]
            xs = f"({xyz[0]:.0f},{xyz[1]:.0f},{xyz[2]:.0f})" if xyz else "—"
            side = "?"
            if xyz:
                side = "WEST" if xyz[0] < GG_X else "EAST"
            print(
                f"  mast={mast(r['frmr'])} idx={idx(r['frmr'])} dele={r['dele']} "
                f"{side} {r['name']} {xs}"
            )

    print("\n==== EAST of GG (X > -21000): door/step/shell hits by plugin ====")
    for i, plug, path, n, loc, me, de, refs in editors:
        east = []
        for r in refs:
            if r["dele"] or not r["xyz"]:
                continue
            if r["xyz"][0] <= GG_X:
                continue
            if not interesting(r["name"] or ""):
                continue
            east.append(r)
        if not east:
            continue
        print(f"\n  [{i}] {plug}  ({len(east)} interesting east refs)")
        for r in sorted(east, key=lambda t: (t["xyz"][0], t["xyz"][1]))[:25]:
            print(
                f"    mast={mast(r['frmr'])} idx={idx(r['frmr'])} "
                f"{r['name']} ({r['xyz'][0]:.0f},{r['xyz'][1]:.0f},{r['xyz'][2]:.0f})"
            )
        if len(east) > 25:
            print(f"    ... +{len(east)-25} more")

    print("\n==== WEST Heddvild/Clagius band (X < -21000): Balmirak + Lucewind ====")
    for label in ("MOBalmirak3.esp", "Balmora Lucewind.ESP"):
        for i, plug, path, n, loc, me, de, refs in editors:
            if plug != label and plug.lower() != label.lower():
                continue
            print(f"\n  {plug}")
            for r in refs:
                if not r["xyz"] and not r["dele"]:
                    continue
                if r["xyz"] and r["xyz"][0] >= GG_X:
                    continue
                nme = (r["name"] or "").lower()
                if not (
                    interesting(r["name"] or "")
                    or "urn" in nme
                    or "basket" in nme
                    or "flora" in nme
                    or "canal" in nme
                ):
                    continue
                xs = (
                    f"({r['xyz'][0]:.0f},{r['xyz'][1]:.0f},{r['xyz'][2]:.0f})"
                    if r["xyz"]
                    else "—"
                )
                print(
                    f"    mast={mast(r['frmr'])} idx={idx(r['frmr'])} dele={r['dele']} "
                    f"{r['name']} {xs}"
                )

    # Who last-writes shared door FRMRs near guilds — sample common door indices
    print("\n==== Last writer for sample east door FRMRs (master doors) ====")
    # collect master door FRMRs from Lucewind east
    luc_refs = None
    for i, plug, path, n, loc, me, de, refs in editors:
        if plug == "Balmora Lucewind.ESP":
            luc_refs = refs
            break
    if luc_refs:
        door_ids = []
        for r in luc_refs:
            if r["dele"] or not r["xyz"]:
                continue
            if r["xyz"][0] <= GG_X:
                continue
            nme = (r["name"] or "").lower()
            if "loaddoor" in nme or "trapdoor" in nme:
                if mast(r["frmr"]) != 0:
                    door_ids.append((idx(r["frmr"]), r["name"], r["xyz"]))
        # for each, find last plugin in LO that touches that FRMR
        for did, dname, dxyz in door_ids[:12]:
            last = None
            for i, plug, path, n, loc, me, de, refs in editors:
                for r in refs:
                    if mast(r["frmr"]) != 0 and idx(r["frmr"]) == did:
                        last = (i, plug, r)
            if last:
                print(
                    f"  door idx={did} {dname} @({dxyz[0]:.0f},{dxyz[1]:.0f}) "
                    f"last=#{last[0]} {last[1]} dele={last[2]['dele']}"
                )


if __name__ == "__main__":
    main()
