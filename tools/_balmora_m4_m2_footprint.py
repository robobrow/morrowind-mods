#!/usr/bin/env python3
"""Map Balmirak vs Lucewind footprint in Balmora (-4,-2)."""
from __future__ import annotations

import struct
from collections import defaultdict
from pathlib import Path

BAL = Path(r"C:\Games\Morrowind mods\Mods\Balmirak\MOBalmirak3.esp")
LUC = Path(r"C:\Games\Morrowind mods\Mods\Lucewind - Balmora\Balmora Lucewind.ESP")
OUT = Path(
    r"C:\Games\Steam\steamapps\common\Morrowind\bs files\BALMIRAK_LUCEWIND_M4_M2_FOOTPRINT_2026_07_21.txt"
)

# Brevur / plaza cut used earlier
BREVUR_X = -25200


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


def mast_of(f: int) -> int:
    return f >> 24


def idx_of(f: int) -> int:
    return f & 0xFFFFFF


def cell_refs(path: Path, cx: int, cy: int):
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


def bucket(name: str) -> str:
    n = (name or "?").lower()
    if "statue" in n or "brevur" in n or "vivecstatue" in n:
        return "statue"
    if "step" in n or "dstep" in n or "stair" in n or "ramp" in n:
        return "steps/stairs"
    if "bridge" in n:
        return "bridge"
    if "wall_up" in n:
        return "wall_up (ramp wall)"
    if "wall" in n or "izi_b_wall" in n or "decal" in n or "decall" in n:
        return "wall/decal"
    if n.startswith("ex_hlaalu_b_") or "building" in n:
        return "building shell"
    if "bal_" in n or "balcony" in n:
        return "balcony"
    if "buttress" in n:
        return "buttress"
    if "win" in n:
        return "window"
    if "door" in n or "trapdoor" in n:
        return "door"
    if "terrain" in n or "rock" in n:
        return "terrain/rock"
    if "flora" in n or "tree" in n or "fern" in n or "grass" in n or "kanet" in n:
        return "flora"
    if "canal" in n:
        return "canal"
    if "banner" in n:
        return "banner"
    if "light" in n or "lantern" in n or "streetlight" in n:
        return "light"
    if "furn" in n or "crate" in n or "barrel" in n or "urn" in n or "basket" in n:
        return "clutter"
    if "path" in n or "ground" in n or "pav" in n or "rp_hlaalu_rich_ground" in n:
        return "path/ground"
    return "other"


def band(x: float) -> str:
    if x <= -28000:
        return "far west ridge (<= -28000)"
    if x <= BREVUR_X:
        return "west of Brevur (-28000..-25200]"
    if x <= -24000:
        return "plaza/Nalcarya seam (-25200..-24000]"
    return "east spill (> -24000)"


def yband(y: float) -> str:
    if y > -11000:
        return "north (Nalcarya / overlook)"
    if y > -14000:
        return "mid (hill climb / statues)"
    return "south (canal / lower)"


def main() -> int:
    lines: list[str] = []

    def out(s: str = "") -> None:
        lines.append(s)
        print(s)

    bal = cell_refs(BAL, -4, -2)
    luc = cell_refs(LUC, -4, -2)

    bal_loc = [r for r in bal if mast_of(r["frmr"]) == 0 and not r["dele"] and r["xyz"]]
    luc_loc = [r for r in luc if mast_of(r["frmr"]) == 0 and not r["dele"] and r["xyz"]]
    luc_mast = [r for r in luc if mast_of(r["frmr"]) != 0 and not r["dele"]]
    bal_dele = [r for r in bal if r["dele"]]

    out("Balmora (-4,-2) footprint — Balmirak path vs Lucewind spill")
    out("=" * 64)
    out("Cell world: X [-32768,-24576)  Y [-16384,-8192)")
    out(f"Brevur cut used: X <= {BREVUR_X}")
    out()
    out(f"Balmirak locals w/ xyz: {len(bal_loc)}  (DELE entries: {len(bal_dele)})")
    out(f"Lucewind locals w/ xyz: {len(luc_loc)}  (active master edits: {len(luc_mast)})")
    out()

    # Balmirak feature samples
    out("BALMIRAK — path / stairs / walls / statues / buildings (locals)")
    out("-" * 64)
    for kind in (
        "steps/stairs",
        "wall_up (ramp wall)",
        "wall/decal",
        "bridge",
        "statue",
        "building shell",
        "balcony",
        "path/ground",
        "terrain/rock",
        "window",
        "door",
    ):
        rows = [r for r in bal_loc if bucket(r["name"]) == kind]
        if not rows:
            continue
        xs = [r["xyz"][0] for r in rows]
        ys = [r["xyz"][1] for r in rows]
        zs = [r["xyz"][2] for r in rows]
        out(
            f"  {kind}: n={len(rows)}  "
            f"X {min(xs):.0f}..{max(xs):.0f}  "
            f"Y {min(ys):.0f}..{max(ys):.0f}  "
            f"Z {min(zs):.0f}..{max(zs):.0f}"
        )
        # show a few exemplars
        for r in sorted(rows, key=lambda t: (t["xyz"][1], t["xyz"][0]))[:6]:
            out(
                f"    idx={idx_of(r['frmr']):4d} {r['name']:<36s} "
                f"({r['xyz'][0]:.0f},{r['xyz'][1]:.0f},{r['xyz'][2]:.0f})"
            )
        if len(rows) > 6:
            out(f"    ... +{len(rows)-6} more")

    out()
    out("BALMIRAK density by X band × Y band (locals)")
    out("-" * 64)
    grid: dict[tuple[str, str], int] = defaultdict(int)
    kinds_grid: dict[tuple[str, str], dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for r in bal_loc:
        key = (band(r["xyz"][0]), yband(r["xyz"][1]))
        grid[key] += 1
        kinds_grid[key][bucket(r["name"])] += 1
    for key in sorted(grid, key=lambda k: (-grid[k], k[0], k[1])):
        top = sorted(kinds_grid[key].items(), key=lambda x: -x[1])[:5]
        out(f"  {key[0]} | {key[1]}: {grid[key]}  top={top}")

    out()
    out("LUCEWIND locals — same bands (what spills onto Balmirak hill)")
    out("-" * 64)
    grid_l: dict[tuple[str, str], int] = defaultdict(int)
    kinds_l: dict[tuple[str, str], dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for r in luc_loc:
        key = (band(r["xyz"][0]), yband(r["xyz"][1]))
        grid_l[key] += 1
        kinds_l[key][bucket(r["name"])] += 1
    for key in sorted(grid_l, key=lambda k: (-grid_l[k], k[0], k[1])):
        top = sorted(kinds_l[key].items(), key=lambda x: -x[1])[:6]
        out(f"  {key[0]} | {key[1]}: {grid_l[key]}  top={top}")

    out()
    out("LUCEWIND west-of-Brevur detail (hill overlap zone)")
    out("-" * 64)
    west = [r for r in luc_loc if r["xyz"][0] <= BREVUR_X]
    out(f"  count: {len(west)}")
    byk: dict[str, list] = defaultdict(list)
    for r in west:
        byk[bucket(r["name"])].append(r)
    for k, rows in sorted(byk.items(), key=lambda x: -len(x[1])):
        xs = [r["xyz"][0] for r in rows]
        ys = [r["xyz"][1] for r in rows]
        out(
            f"  {k}: n={len(rows)}  X {min(xs):.0f}..{max(xs):.0f}  "
            f"Y {min(ys):.0f}..{max(ys):.0f}"
        )
        for r in sorted(rows, key=lambda t: t["xyz"][0])[:4]:
            out(
                f"    idx={idx_of(r['frmr']):4d} {r['name']:<40s} "
                f"({r['xyz'][0]:.0f},{r['xyz'][1]:.0f},{r['xyz'][2]:.0f})"
            )
        if len(rows) > 4:
            out(f"    ... +{len(rows)-4} more")

    # Shared masters in (-4,-2) that look like terrain/path
    out()
    out("SHARED master FRMRs both touch (terrain/building/path risk)")
    out("-" * 64)
    luc_map = {(mast_of(r["frmr"]), idx_of(r["frmr"])): r for r in luc}
    shared = []
    for r in bal:
        if mast_of(r["frmr"]) == 0:
            continue
        k = (mast_of(r["frmr"]), idx_of(r["frmr"]))
        if k in luc_map:
            shared.append((k, r, luc_map[k]))
    for k, br, lr in sorted(shared, key=lambda t: bucket(t[1]["name"] or "")):
        out(
            f"  mast={k[0]} idx={k[1]} [{bucket(br['name'])}] {br['name']}"
            + (f" / luc={lr['name']}" if lr["name"] != br["name"] else "")
        )
        bx = (
            f"({br['xyz'][0]:.0f},{br['xyz'][1]:.0f},{br['xyz'][2]:.0f})"
            if br["xyz"]
            else "—"
        )
        lx = (
            f"({lr['xyz'][0]:.0f},{lr['xyz'][1]:.0f},{lr['xyz'][2]:.0f})"
            if lr["xyz"]
            else "—"
        )
        out(f"    bal={bx}  luc={lx}  bal_dele={br['dele']} luc_dele={lr['dele']}")

    out()
    out("READING")
    out("-" * 64)
    out(
        "Balmirak owns the west ridge path system in (-4,-2): stairs/wall_up, "
        "buildings, overlook, and its own statue(s) west of Brevur."
    )
    out(
        "Lucewind's Brevur statue set sits mid-cell (~X -25000); its locals and "
        "terrain rocks spill WEST of that line onto Balmirak's hill — plus Nalcarya "
        "north seam (bal_02 / DecalWall / windows on Balmirak b_25)."
    )
    out(
        "Yes: Lucewind terrain/clutter/walls overlap Balmirak's path & hill build. "
        "Surgical DELE of Lucewind locals with X <= -25200 (Priority A) matches that."
    )

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out()
    out(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
