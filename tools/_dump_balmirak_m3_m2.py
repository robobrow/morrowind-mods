#!/usr/bin/env python3
"""Detail Balmirak vs Lucewind in Balmora (-3,-2)."""
from __future__ import annotations

import struct
from collections import defaultdict
from pathlib import Path

BAL = Path(r"C:\Games\Morrowind mods\Mods\Balmirak\MOBalmirak3.esp")
LUC = Path(r"C:\Games\Morrowind mods\Mods\Lucewind - Balmora\Balmora Lucewind.ESP")
OUT = Path(
    r"C:\Games\Steam\steamapps\common\Morrowind\bs files\BALMIRAK_LUCEWIND_M3_M2_DETAIL_2026_07_20.txt"
)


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


def mast_of(frmr: int) -> int:
    return frmr >> 24


def idx_of(frmr: int) -> int:
    return frmr & 0xFFFFFF


def cell_refs(path: Path, cx: int, cy: int):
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
                flags, x, y = struct.unpack_from("<Iii", p, 0)
                data = (flags, x, y)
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
            return name, refs
    return None, []


def fmt_xyz(xyz):
    if not xyz:
        return "(no xyz — scale/rot/owner-only or deleted)"
    return f"({xyz[0]:.0f}, {xyz[1]:.0f}, {xyz[2]:.0f})"


def main() -> int:
    lines: list[str] = []

    def out(s: str = "") -> None:
        lines.append(s)
        print(s)

    _, bal = cell_refs(BAL, -3, -2)
    _, luc = cell_refs(LUC, -3, -2)
    luc_map = {(mast_of(r["frmr"]), idx_of(r["frmr"])): r for r in luc}

    bal_locals = [
        r for r in bal if mast_of(r["frmr"]) == 0 and not r["dele"]
    ]
    bal_mast = [r for r in bal if mast_of(r["frmr"]) != 0 and not r["dele"]]
    bal_dele = [r for r in bal if r["dele"]]

    shared = []
    bal_only_mast = []
    for r in bal_mast:
        k = (mast_of(r["frmr"]), idx_of(r["frmr"]))
        if k in luc_map:
            shared.append((k, r, luc_map[k]))
        else:
            bal_only_mast.append(r)

    out("Balmora (-3,-2) — Balmirak vs Lucewind detail")
    out("=" * 60)
    out(f"Balmirak total refs: {len(bal)}")
    out(f"  locals (adds):     {len(bal_locals)}")
    out(f"  master edits:      {len(bal_mast)}")
    out(f"  DELE:              {len(bal_dele)}")
    out(f"Lucewind total refs: {len(luc)}")
    out(f"SHARED master FRMRs: {len(shared)}")
    out(f"Balmirak-only master edits (Lucewind doesn't touch): {len(bal_only_mast)}")
    out()
    out("Cell world: X [-24576,-16384)  Y [-16384,-8192)  — main Balmora / GG / Odai")
    out()

    out("SHARED MASTER FRMRs (both edit — Lucewind last-writes)")
    out("-" * 60)
    for k, br, lr in sorted(shared, key=lambda t: (t[0][0], t[0][1])):
        out(
            f"  mast={k[0]} idx={k[1]}  {br['name']}"
            + (f"  [luc name={lr['name']}]" if lr["name"] != br["name"] else "")
        )
        out(f"    Balmirak xyz: {fmt_xyz(br['xyz'])}")
        out(f"    Lucewind xyz: {fmt_xyz(lr['xyz'])}")
    out()

    out("BALMIRAK LOCAL ADDS (mast=0, not DELE)")
    out("-" * 60)
    for r in sorted(bal_locals, key=lambda x: idx_of(x["frmr"])):
        out(
            f"  idx={idx_of(r['frmr']):4d}  {r['name']:<40s}  {fmt_xyz(r['xyz'])}"
        )
    out()

    if bal_only_mast:
        out("BALMIRAK MASTER EDITS not shared with Lucewind")
        out("-" * 60)
        for r in bal_only_mast:
            out(
                f"  mast={mast_of(r['frmr'])} idx={idx_of(r['frmr'])}  "
                f"{r['name']}  {fmt_xyz(r['xyz'])}"
            )
        out()

    if bal_dele:
        out("BALMIRAK DELE in this cell")
        out("-" * 60)
        for r in bal_dele:
            out(
                f"  mast={mast_of(r['frmr'])} idx={idx_of(r['frmr'])}  {r['name']}"
            )
        out()

    # Kind summary for locals
    kinds: dict[str, int] = defaultdict(int)
    for r in bal_locals:
        n = (r["name"] or "?").lower()
        if "step" in n:
            kinds["steps"] += 1
        elif "win" in n:
            kinds["window"] += 1
        elif n.startswith("ex_hlaalu_b_"):
            kinds["building shell"] += 1
        elif "door" in n:
            kinds["door"] += 1
        elif "wall" in n:
            kinds["wall"] += 1
        else:
            kinds[n] += 1
    out("Balmirak local kinds:")
    for k, v in sorted(kinds.items(), key=lambda x: -x[1]):
        out(f"  {k}: {v}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out()
    out(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
