#!/usr/bin/env python3
"""Dump exterior CELL overlap Balmirak vs Lucewind for surgical DELE map."""
from __future__ import annotations

import struct
from collections import defaultdict
from pathlib import Path

BAL = Path(r"C:\Games\Morrowind mods\Mods\Balmirak\MOBalmirak3.esp")
LUC = Path(r"C:\Games\Morrowind mods\Mods\Lucewind - Balmora\Balmora Lucewind.ESP")
OUT = Path(r"C:\Games\Steam\steamapps\common\Morrowind\bs files\BALMIRAK_LUCEWIND_OVERLAP_2026_07_20.txt")
BREVUR_X = -25200


def read_records(path: Path):
    data = path.read_bytes()
    i = 0
    n = len(data)
    while i + 16 <= n:
        rtype = data[i : i + 4]
        size = struct.unpack_from("<I", data, i + 4)[0]
        body = data[i + 16 : i + 16 + size]
        yield rtype, body
        i += 16 + size


def parse_subs(body: bytes):
    i = 0
    while i + 8 <= len(body):
        st = body[i : i + 4]
        ss = struct.unpack_from("<I", body, i + 4)[0]
        payload = body[i + 8 : i + 8 + ss]
        yield st, payload
        i += 8 + ss


def zstr(b: bytes) -> str:
    return b.split(b"\x00", 1)[0].decode("latin-1", errors="replace")


def mast_of(frmr: int) -> int:
    return frmr >> 24


def idx_of(frmr: int) -> int:
    return frmr & 0xFFFFFF


def cell_info(path: Path):
    cells = []
    for rtype, body in read_records(path):
        if rtype != b"CELL":
            continue
        name = None
        data = None
        refs = []
        for st, payload in parse_subs(body):
            if st == b"NAME" and name is None:
                name = zstr(payload)
            elif st == b"DATA" and data is None and len(payload) >= 12:
                flags = struct.unpack_from("<I", payload, 0)[0]
                cx = struct.unpack_from("<i", payload, 4)[0]
                cy = struct.unpack_from("<i", payload, 8)[0]
                data = (flags, cx, cy)
            elif st == b"FRMR" and len(payload) >= 4:
                frmr = struct.unpack_from("<I", payload, 0)[0]
                refs.append({"frmr": frmr, "name": None, "xyz": None, "dele": False})
            elif st == b"NAME" and refs and refs[-1]["name"] is None:
                refs[-1]["name"] = zstr(payload)
            elif st == b"DATA" and refs and refs[-1]["xyz"] is None and len(payload) >= 12:
                x, y, z = struct.unpack_from("<fff", payload, 0)
                refs[-1]["xyz"] = (x, y, z)
            elif st == b"DELE" and refs:
                refs[-1]["dele"] = True
        if data is None:
            continue
        flags, cx, cy = data
        interior = bool(flags & 0x01)
        cells.append(
            {
                "name": name or "",
                "interior": interior,
                "cx": cx,
                "cy": cy,
                "refs": refs,
            }
        )
    return cells


def kind_bucket(n: str) -> str:
    n = (n or "?").lower()
    if "statue" in n or "brevur" in n:
        return "statue/brevur"
    if "door" in n or "trapdoor" in n:
        return "door"
    if "wall" in n:
        return "wall"
    if "step" in n or "dstep" in n:
        return "steps"
    if n.startswith("ex_hlaalu_b_") or "building" in n:
        return "building (ex_hlaalu_b_*)"
    if "buttress" in n:
        return "buttress"
    if "bal" in n or "balcony" in n:
        return "balcony"
    if "win" in n:
        return "window"
    if "banner" in n:
        return "banner"
    if "dock" in n:
        return "dock"
    if "light" in n or n.startswith("light_"):
        return "light"
    if "furn" in n or "misc" in n:
        return "furn/misc"
    if "flora" in n or "tree" in n:
        return "flora"
    if "collision" in n or "inviso" in n:
        return "collision"
    return f"other:{n[:48]}"


def count_kinds(refs):
    kinds: dict[str, int] = defaultdict(int)
    for r in refs:
        kinds[kind_bucket(r["name"] or "")] += 1
    return dict(sorted(kinds.items(), key=lambda x: -x[1]))


def main() -> int:
    lines: list[str] = []

    def out(s: str = "") -> None:
        lines.append(s)
        print(s)

    bal = cell_info(BAL)
    luc = cell_info(LUC)
    bal_ext = {(c["cx"], c["cy"]): c for c in bal if not c["interior"]}
    luc_ext = {(c["cx"], c["cy"]): c for c in luc if not c["interior"]}
    bal_int = [c for c in bal if c["interior"]]

    out("BALMIRAK vs LUCEWIND exterior overlap — 2026-07-20")
    out("=" * 60)
    out(f"Balmirak: {BAL}")
    out(f"Lucewind: {LUC}")
    out()
    out(f"Balmirak interiors (named Balmirak,*): {len(bal_int)}")
    out(f"Balmirak exterior cells: {len(bal_ext)} -> {sorted(bal_ext)}")
    out(f"Lucewind exterior cells: {len(luc_ext)} -> {sorted(luc_ext)}")
    overlap = sorted(set(bal_ext) & set(luc_ext))
    out(f"OVERLAP: {overlap}")
    out()

    for key in sorted(bal_ext):
        c = bal_ext[key]
        locs = [r for r in c["refs"] if mast_of(r["frmr"]) == 0 and not r["dele"]]
        mast = [r for r in c["refs"] if mast_of(r["frmr"]) != 0 and not r["dele"]]
        dele = [r for r in c["refs"] if r["dele"]]
        out(
            f"BAL ({key[0]},{key[1]}): refs={len(c['refs'])} local={len(locs)} "
            f"mast_edit={len(mast)} dele={len(dele)}"
        )
    out()
    for key in sorted(luc_ext):
        c = luc_ext[key]
        locs = [r for r in c["refs"] if mast_of(r["frmr"]) == 0 and not r["dele"]]
        mast = [r for r in c["refs"] if mast_of(r["frmr"]) != 0 and not r["dele"]]
        out(
            f"LUC ({key[0]},{key[1]}): refs={len(c['refs'])} local={len(locs)} "
            f"mast_edit={len(mast)}"
        )

    out()
    out("SHARED MASTER FRMRs (both touch same vanilla/master ref) — last writer wins move/DELE")
    out("-" * 60)
    for key in overlap:
        b, l = bal_ext[key], luc_ext[key]
        lmap = {(mast_of(r["frmr"]), idx_of(r["frmr"])): r for r in l["refs"]}
        shared = []
        for r in b["refs"]:
            k = (mast_of(r["frmr"]), idx_of(r["frmr"]))
            if k[0] == 0:
                continue
            if k in lmap:
                shared.append((k, r, lmap[k]))
        out(f"  {key}: {len(shared)} shared master refs")
        # kind of shared
        kinds = defaultdict(int)
        for _, br, lr in shared:
            kinds[kind_bucket(br["name"] or lr["name"] or "")] += 1
        out(f"    kinds: {dict(sorted(kinds.items(), key=lambda x: -x[1]))}")
        for k, br, lr in shared[:12]:
            out(
                f"    mast={k[0]} idx={k[1]} bal={br['name']} luc={lr['name']} "
                f"bal_xyz={br['xyz']} luc_xyz={lr['xyz']}"
            )
        if len(shared) > 12:
            out(f"    ... +{len(shared)-12} more")

    out()
    out(f"LUCEWIND LOCALS by X band (Brevur line X~={BREVUR_X})")
    out("-" * 60)
    for key in overlap:
        l = luc_ext[key]
        locs = [
            r
            for r in l["refs"]
            if mast_of(r["frmr"]) == 0 and not r["dele"] and r["xyz"]
        ]
        west = [r for r in locs if r["xyz"][0] <= BREVUR_X]
        mid = [r for r in locs if BREVUR_X < r["xyz"][0] <= -22000]
        east = [r for r in locs if r["xyz"][0] > -22000]
        out(
            f"  LUC {key}: xyz_locals={len(locs)} "
            f"west(<= {BREVUR_X})={len(west)} mid={len(mid)} east(>-22000)={len(east)}"
        )
        if west:
            out(f"    WEST kinds: {count_kinds(west)}")
        if mid:
            out(f"    MID kinds: {count_kinds(mid)}")

    out()
    out("BALMIRAK LOCALS by X band (-4,-2 focus)")
    out("-" * 60)
    for key in overlap:
        b = bal_ext[key]
        locs = [
            r
            for r in b["refs"]
            if mast_of(r["frmr"]) == 0 and not r["dele"] and r["xyz"]
        ]
        west = [r for r in locs if r["xyz"][0] <= BREVUR_X]
        mid = [r for r in locs if BREVUR_X < r["xyz"][0] <= -22000]
        east = [r for r in locs if r["xyz"][0] > -22000]
        out(
            f"  BAL {key}: xyz_locals={len(locs)} west={len(west)} mid={len(mid)} east={len(east)}"
        )
        if west:
            out(f"    WEST kinds: {count_kinds(west)}")
        if mid and key == (-4, -2):
            out(f"    MID kinds: {count_kinds(mid)}")

    out()
    out("STATUE / BREVUR markers")
    out("-" * 60)
    for label, cells in (("LUC", luc_ext), ("BAL", bal_ext)):
        for key, c in sorted(cells.items()):
            for r in c["refs"]:
                n = (r["name"] or "").lower()
                if "statue" in n or "brevur" in n:
                    out(
                        f"  {label} {key} mast={mast_of(r['frmr'])} idx={idx_of(r['frmr'])} "
                        f"{r['name']} xyz={r['xyz']}"
                    )

    # Also list Lucewind-only cells (no Balmirak) — leave alone
    luc_only = sorted(set(luc_ext) - set(bal_ext))
    bal_only = sorted(set(bal_ext) - set(luc_ext))
    out()
    out(f"Lucewind-only exteriors (no Balmirak cell edit): {luc_only}")
    out(f"Balmirak-only exteriors (no Lucewind cell edit): {bal_only}")

    # Proposed map
    out()
    out("PROPOSED SURGICAL MAP")
    out("=" * 60)
    out("KEEP Lucewind as last writer for town core: (-2,-2), (-3,-2) east of GG / canal,")
    out("  and generally X > -25200 in (-4,-2) (plaza side of Brevur statues).")
    out("DELE Lucewind LOCALS (mast=0) in Balmirak west:")
    out("  Priority A: (-4,-2) X <= -25200  (west of Brevur)")
    if (-4, -3) in luc_ext:
        out("  Priority B: (-4,-3) entire cell if Balmirak owns west gash (check below)")
    out("  Do NOT DELE shared master FRMRs blindly — prefer DELE Lucewind locals only;")
    out("  if Lucewind last-writes a master FRMR Balmirak also moves, either load Balmirak")
    out("  after Lucewind for that cell OR patch Balmirak's intended transform after.")
    out("ALREADY DONE: GG well+platform DELE in (-3,-2) FRMR 426/431.")

    # (-4,-3) presence
    for key in [(-4, -3), (-5, -2), (-5, -3), (-3, -3)]:
        out(
            f"  cell {key}: bal={'yes' if key in bal_ext else 'no'} "
            f"luc={'yes' if key in luc_ext else 'no'}"
        )

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out()
    out(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
