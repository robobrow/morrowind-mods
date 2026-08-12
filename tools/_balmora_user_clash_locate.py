#!/usr/bin/env python3
"""Locate user-reported Balmora clash meshes across Lucewind/Balmirak/nearby."""
from __future__ import annotations

import struct
from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")
TARGETS = [
    "ex_hlaalu_b_25",
    "ex_hlaalu_bal_02",
    "t_de_set_x_decallwall_19",
    "ex_hlaalu_steps_05",
    "ex_hlaalu_b_14",
    "ex_hlaalu_wall_up_02",
    "ex_hlaalu_wall_01",
    "ex_hlaalu_win_01",
    "clagius",
    "heddvild",
    "nalcarya",
    "fighters",
    "banner",
]

ESP_GLOBS = [
    MODS / "Lucewind - Balmora" / "Balmora Lucewind.ESP",
    MODS / "Balmirak" / "MOBalmirak3.esp",
    MODS / "Kado Lucewind GG Well Platform Delete" / "Kado Lucewind GG Well Platform Delete.ESP",
]


def find_esps():
    # also scan for Guilds Expanded, TR bits that might place decallwall
    names = []
    for p in MODS.iterdir():
        if not p.is_dir():
            continue
        low = p.name.lower()
        if any(
            k in low
            for k in (
                "guild",
                "nalcarya",
                "tamriel",
                "project atlas",
                "oaab",
                "balmora",
                "lucewind",
                "balmirak",
                "dune",
            )
        ):
            for esp in p.rglob("*.esp"):
                names.append(esp)
            for esp in p.rglob("*.ESP"):
                names.append(esp)
    # dedupe
    seen = set()
    out = []
    for e in names:
        k = str(e).lower()
        if k not in seen:
            seen.add(k)
            out.append(e)
    return out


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


def scan_esp(path: Path, needles: list[str]):
    needles_l = [n.lower() for n in needles]
    hits = []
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
        if not data or (data[0] & 1):
            continue
        cx, cy = data[1], data[2]
        # only Balmora-ish
        if not (-5 <= cx <= -2 and -4 <= cy <= -1):
            continue
        for r in refs:
            n = (r["name"] or "").lower()
            if not n:
                continue
            if any(nd in n for nd in needles_l):
                hits.append(
                    {
                        "cell": (cx, cy),
                        "cellname": name,
                        "mast": mast_of(r["frmr"]),
                        "idx": idx_of(r["frmr"]),
                        "name": r["name"],
                        "xyz": r["xyz"],
                        "dele": r["dele"],
                    }
                )
    return hits


def fmt(xyz):
    if not xyz:
        return "—"
    return f"({xyz[0]:.0f},{xyz[1]:.0f},{xyz[2]:.0f})"


def main():
    focus = [
        "ex_hlaalu_b_25",
        "ex_hlaalu_bal_02",
        "t_de_set_x_decallwall_19",
        "ex_hlaalu_b_14",
        "ex_hlaalu_steps_05",
        "ex_hlaalu_wall_up_02",
        "ex_hlaalu_wall_01",
        "ex_hlaalu_win_01",
    ]
    # primary plugins
    primary = [
        MODS / "Lucewind - Balmora" / "Balmora Lucewind.ESP",
        MODS / "Balmirak" / "MOBalmirak3.esp",
    ]
    # find who has decallwall / nalcarya related
    extra = []
    for esp in find_esps():
        low = esp.name.lower()
        if any(
            k in low
            for k in (
                "lucewind",
                "balmirak",
                "guild",
                "tamriel_data",
                "tr_",
                "oaab",
                "atlas",
                "dune",
                "beautiful",
            )
        ):
            extra.append(esp)

    plugins = []
    seen = set()
    for p in primary + extra:
        k = str(p).lower()
        if p.is_file() and k not in seen:
            seen.add(k)
            plugins.append(p)

    print(f"Scanning {len(plugins)} plugins for clash ids...\n")

    # For each focus object, show hits in (-4/-3, -2/-1) from Lucewind + Balmirak first
    for label, path in [
        ("LUCEWIND", primary[0]),
        ("BALMIRAK", primary[1]),
    ]:
        hits = scan_esp(path, focus)
        print(f"==== {label} ({path.name}) ====")
        by_cell = {}
        for h in hits:
            by_cell.setdefault(h["cell"], []).append(h)
        for cell in sorted(by_cell):
            # filter noise: wall_01 and win_01 are huge — only print if near interest zones
            rows = by_cell[cell]
            interesting = []
            for h in rows:
                n = h["name"].lower()
                if n in (
                    "ex_hlaalu_b_25",
                    "ex_hlaalu_bal_02",
                    "t_de_set_x_decallwall_19",
                    "ex_hlaalu_b_14",
                    "ex_hlaalu_wall_up_02",
                ):
                    interesting.append(h)
                elif n == "ex_hlaalu_steps_05" and h["xyz"] and h["xyz"][0] < -22000:
                    interesting.append(h)
                elif n == "ex_hlaalu_wall_01" and h["xyz"] and h["xyz"][0] < -24000:
                    interesting.append(h)
                elif n == "ex_hlaalu_win_01" and h["xyz"] and h["xyz"][0] < -23000:
                    interesting.append(h)
            if not interesting and cell not in [(-3, -2), (-4, -2), (-3, -1)]:
                continue
            show = interesting if interesting else rows[:8]
            print(f"  cell {cell} ({len(rows)} focus hits, showing {len(show)})")
            for h in sorted(show, key=lambda x: (x["name"], x["idx"]))[:40]:
                print(
                    f"    mast={h['mast']} idx={h['idx']} dele={h['dele']} "
                    f"{h['name']} {fmt(h['xyz'])}"
                )
        print()

    # Who places t_de_set_x_decallwall_19 near Balmora
    print("==== t_de_set_x_decallwall_19 near Balmora (any scanned mod) ====")
    for path in plugins:
        hits = [
            h
            for h in scan_esp(path, ["t_de_set_x_decallwall_19"])
            if -5 <= h["cell"][0] <= -2 and -3 <= h["cell"][1] <= -1
        ]
        if hits:
            print(f"  {path.parent.name} / {path.name}: {len(hits)}")
            for h in hits[:12]:
                print(
                    f"    {h['cell']} mast={h['mast']} idx={h['idx']} "
                    f"dele={h['dele']} {fmt(h['xyz'])}"
                )

    # Pair proximity: b_25 near bal_02 in Lucewind (-3,-2) or (-4,-2)
    print("\n==== Lucewind proximity: b_25 vs bal_02 (same cell, within 800u) ====")
    luc = scan_esp(primary[0], ["ex_hlaalu_b_25", "ex_hlaalu_bal_02"])
    b25 = [h for h in luc if h["name"].lower() == "ex_hlaalu_b_25" and h["xyz"] and not h["dele"]]
    bal = [h for h in luc if h["name"].lower() == "ex_hlaalu_bal_02" and h["xyz"] and not h["dele"]]
    for a in b25:
        for b in bal:
            if a["cell"] != b["cell"]:
                continue
            dx = a["xyz"][0] - b["xyz"][0]
            dy = a["xyz"][1] - b["xyz"][1]
            dz = a["xyz"][2] - b["xyz"][2]
            dist = (dx * dx + dy * dy + dz * dz) ** 0.5
            if dist < 800:
                print(
                    f"  {a['cell']} dist={dist:.0f} "
                    f"b_25@{fmt(a['xyz'])} idx={a['idx']} | "
                    f"bal_02@{fmt(b['xyz'])} idx={b['idx']}"
                )

    print("\n==== Lucewind: b_14 + steps_05 near Heddvild (west -3,-2) ====")
    luc2 = scan_esp(
        primary[0], ["ex_hlaalu_b_14", "ex_hlaalu_steps_05", "heddvild"]
    )
    for h in luc2:
        if h["cell"] != (-3, -2):
            continue
        if h["xyz"] and h["xyz"][0] > -21000:
            continue
        print(
            f"  mast={h['mast']} idx={h['idx']} dele={h['dele']} "
            f"{h['name']} {fmt(h['xyz'])}"
        )

    print("\n==== Lucewind: wall_up_02 in (-4,-2)/(-3,-2) ====")
    for h in scan_esp(primary[0], ["ex_hlaalu_wall_up_02"]):
        if h["cell"] in [(-4, -2), (-3, -2), (-4, -3)]:
            print(
                f"  {h['cell']} mast={h['mast']} idx={h['idx']} dele={h['dele']} "
                f"{fmt(h['xyz'])}"
            )

    print("\n==== Balmirak: wall_up_02 / wall_01 / win near seam (-4,-2) east edge ====")
    for h in scan_esp(
        primary[1],
        ["ex_hlaalu_wall_up_02", "ex_hlaalu_wall_01", "ex_hlaalu_win_01"],
    ):
        if h["cell"] != (-4, -2) or not h["xyz"]:
            continue
        # east of Brevur toward town: X > -26000
        if h["xyz"][0] < -27000:
            continue
        if "wall_up" in h["name"].lower() or (
            "win" in h["name"].lower() and h["xyz"][0] > -25500
        ):
            print(
                f"  mast={h['mast']} idx={h['idx']} dele={h['dele']} "
                f"{h['name']} {fmt(h['xyz'])}"
            )
        elif "wall_01" in h["name"].lower() and h["xyz"][0] > -26000:
            print(
                f"  mast={h['mast']} idx={h['idx']} dele={h['dele']} "
                f"{h['name']} {fmt(h['xyz'])}"
            )


if __name__ == "__main__":
    main()
