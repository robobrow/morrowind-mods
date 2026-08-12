#!/usr/bin/env python3
"""Bathhouse vs Lucewind — what Bathhouse adds/overwrites in Balmora exteriors."""
from __future__ import annotations

import struct
from collections import defaultdict
from pathlib import Path

BATH = Path(
    r"C:\Games\Morrowind mods\Mods\Balmora - Bathhouse - Revisited\Balmora Bathhouse 1.03.esp"
)
LUC = Path(r"C:\Games\Morrowind mods\Mods\Lucewind - Balmora\Balmora Lucewind.ESP")
CLEAN = Path(
    r"C:\Games\Morrowind mods\Mods\Kado Bathhouse Clean (No Dirty Cells)\Kado Bathhouse Clean.ESP"
)
OUT = Path(
    r"C:\Games\Steam\steamapps\common\Morrowind\bs files\BATHHOUSE_VS_LUCEWIND_2026_07_21.txt"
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


def mast(f: int) -> int:
    return f >> 24


def idx(f: int) -> int:
    return f & 0xFFFFFF


def all_cells(path: Path):
    """Yield (interior, cx, cy, name, refs)."""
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
        if not data:
            continue
        flags, cx, cy = data
        yield bool(flags & 1), cx, cy, name or "", refs


def kind(name: str) -> str:
    n = (name or "?").lower()
    if "door" in n or "trapdoor" in n:
        return "door"
    if "step" in n or "dstep" in n:
        return "steps"
    if "wall_up" in n:
        return "wall_up"
    if "wall" in n:
        return "wall"
    if "buttress" in n:
        return "buttress"
    if n.startswith("ex_hlaalu_b_") or n.startswith("ex_velothi"):
        return "building"
    if "win" in n:
        return "window"
    if "banner" in n or "sign" in n:
        return "banner/sign"
    if "light" in n or "lantern" in n:
        return "light"
    if "flora" in n or "tree" in n:
        return "flora"
    if "terrain" in n or "rock" in n:
        return "terrain"
    return "other:" + (name or "?")[:40]


def fmt(xyz):
    if not xyz:
        return "—"
    return f"({xyz[0]:.0f},{xyz[1]:.0f},{xyz[2]:.0f})"


def main() -> int:
    lines: list[str] = []

    def out(s: str = "") -> None:
        lines.append(s)
        print(s)

    bath_cells = list(all_cells(BATH))
    luc_ext = {}
    for interior, cx, cy, name, refs in all_cells(LUC):
        if not interior:
            luc_ext[(cx, cy)] = {(mast(r["frmr"]), idx(r["frmr"])): r for r in refs}

    out("Bathhouse 1.03 vs Lucewind — exterior add/overwrite audit")
    out("=" * 64)
    out(f"Bathhouse: {BATH}")
    out(f"Lucewind:  {LUC}")
    out(f"Clean ESP exists: {CLEAN.is_file()} (not required for this audit)")
    out()

    # Cell inventory
    out("BATHHOUSE CELL INVENTORY")
    out("-" * 64)
    for interior, cx, cy, name, refs in sorted(
        bath_cells, key=lambda t: (not t[0], t[1], t[2], t[3])
    ):
        loc = sum(1 for r in refs if mast(r["frmr"]) == 0 and not r["dele"])
        me = sum(1 for r in refs if mast(r["frmr"]) != 0 and not r["dele"])
        de = sum(1 for r in refs if r["dele"])
        label = f"INT {name!r}" if interior else f"EXT ({cx},{cy})"
        out(f"  {label}: refs={len(refs)} local={loc} mast_edit={me} dele={de}")

    # Focus exterior Balmora-ish
    out()
    out("EXTERIOR DETAIL (non-empty)")
    out("-" * 64)
    for interior, cx, cy, name, refs in bath_cells:
        if interior:
            continue
        if not refs:
            out(f"  ({cx},{cy}): EMPTY cell record (dirty stamp)")
            continue
        out(f"\n  === ({cx},{cy}) — {len(refs)} refs ===")
        locals_ = [r for r in refs if mast(r["frmr"]) == 0 and not r["dele"]]
        masters = [r for r in refs if mast(r["frmr"]) != 0 and not r["dele"]]
        deles = [r for r in refs if r["dele"]]

        out(f"  ADDS (locals): {len(locals_)}")
        kinds: dict[str, int] = defaultdict(int)
        for r in locals_:
            kinds[kind(r["name"] or "")] += 1
        out(f"    kinds: {dict(sorted(kinds.items(), key=lambda x: -x[1]))}")
        for r in sorted(
            locals_,
            key=lambda t: (
                t["xyz"][0] if t["xyz"] else 0,
                t["xyz"][1] if t["xyz"] else 0,
            ),
        ):
            out(
                f"    + idx={idx(r['frmr']):4d}  {r['name']:<36s} {fmt(r['xyz'])}"
            )

        out(f"  OVERWRITES (master edits, not DELE): {len(masters)}")
        luc_map = luc_ext.get((cx, cy), {})
        for r in masters:
            k = (mast(r["frmr"]), idx(r["frmr"]))
            luc_r = luc_map.get(k)
            shared = "ALSO-IN-LUCEWIND" if luc_r else "lucewind-silent"
            out(
                f"    ~ mast={k[0]} idx={k[1]}  {r['name']:<36s} bath={fmt(r['xyz'])}  [{shared}]"
            )
            if luc_r:
                out(
                    f"      lucewind: dele={luc_r['dele']} xyz={fmt(luc_r['xyz'])} "
                    f"name={luc_r['name']}"
                )

        if deles:
            out(f"  DELE: {len(deles)}")
            for r in deles:
                k = (mast(r["frmr"]), idx(r["frmr"]))
                luc_r = luc_map.get(k)
                out(
                    f"    - mast={k[0]} idx={k[1]}  {r['name']}  "
                    f"[lucewind={'yes' if luc_r else 'no'}]"
                )

    # (-3,-2) proximity to guild cluster
    out()
    out("(-3,-2) BATHHOUSE refs vs guild cluster (signs ~ -22288,-14000)")
    out("-" * 64)
    gx, gy = -22288.0, -13900.0
    for interior, cx, cy, name, refs in bath_cells:
        if interior or (cx, cy) != (-3, -2):
            continue
        for r in refs:
            if not r["xyz"] or r["dele"]:
                continue
            dx = r["xyz"][0] - gx
            dy = r["xyz"][1] - gy
            dist = (dx * dx + dy * dy) ** 0.5
            out(
                f"  dist_to_guilds={dist:.0f}  "
                f"{'local' if mast(r['frmr'])==0 else 'master'} "
                f"idx={idx(r['frmr'])}  {r['name']}  {fmt(r['xyz'])}"
            )

    out()
    out("READING")
    out("-" * 64)
    out(
        "Bathhouse loads AFTER Lucewind, so any shared master FRMR in the same "
        "exterior cell is a last-write stomp on Lucewind."
    )
    out(
        "Locals Bathhouse adds sit on top of Lucewind geometry (z-fight / door gap risk) "
        "even when FRMRs are not shared."
    )

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out()
    out(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
