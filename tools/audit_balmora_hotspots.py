#!/usr/bin/env python3
"""Audit which enabled plugins last-write Balmora exterior cells + key refs.

Reports per-cell last writer, FRMR count, and who places:
  - bath_ / Baltol door
  - well / platform / gildergreen tree
  - Balmirak / statue / mountain-ish objects (heuristic names)
"""
from __future__ import annotations

import re
import struct
import subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
OUT = ROOT / "bs files" / "BALMORA_HOTSPOT_AUDIT_2026_07_20.txt"

CELLS = [
    "balmora (-2, -2)",
    "balmora (-3, -2)",
    "balmora (-4, -2)",
    "balmora (-3, -3)",
    "balmora (-4, -3)",
    "balmora (-2, -3)",
]

INTEREST = re.compile(
    r"bath_|baltol|well|platform|gilder|flora_tree_gl|statue|balmirak|"
    r"ex_hlaalu|ex_velothi|door|canal|bridge|steps|stair|plaza|market|"
    r"VG_|luce|mcdagoth|dagoth",
    re.I,
)


def load_plugins() -> list[str]:
    path = PROFILE / "loadorder.txt"
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def find_esp(name: str) -> Path | None:
    hits = [
        p
        for p in MODS.rglob(name)
        if p.is_file() and "tes3cmdbck" not in str(p).lower()
    ]
    if not hits:
        # Data Files
        p = ROOT / "Data Files" / name
        if p.is_file():
            return p
        return None
    # Prefer non-optional nested copies that match exact name
    hits.sort(key=lambda p: (len(str(p)), str(p)))
    return hits[0]


def dump_cell(esp: Path, cell: str) -> str:
    r = subprocess.run(
        [
            str(ROOT / "tes3cmd.exe"),
            "dump",
            "--type",
            "CELL",
            "--id",
            cell,
            str(esp),
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        errors="replace",
    )
    return r.stdout or ""


def parse_dump(text: str) -> dict:
    """Return {frmr_count, names:set, interesting:[(name, line hint)]}."""
    names = []
    for m in re.finditer(r"NAME:\s*Name:(.+)", text):
        names.append(m.group(1).strip())
    # Drop first NAME if it is the cell name "Balmora"
    obj_names = [n for n in names if n.lower() != "balmora" and n != ""]
    frmr = len(re.findall(r"\*FRMR:", text))
    interesting = [n for n in obj_names if INTEREST.search(n)]
    return {
        "frmr": frmr,
        "names": obj_names,
        "interesting": interesting,
        "raw_len": len(text),
        "has_cell": "Record: CELL" in text or "Coordinates:" in text,
    }


def main() -> None:
    plugins = load_plugins()
    lines: list[str] = []
    lines.append("Balmora hotspot CELL audit")
    lines.append(f"Plugins in loadorder: {len(plugins)}")
    lines.append("")

    # Per cell: last writer chain
    cell_writers: dict[str, list[tuple[str, dict]]] = defaultdict(list)
    who_interest: dict[str, list[str]] = defaultdict(list)

    for i, plug in enumerate(plugins):
        esp = find_esp(plug)
        if not esp:
            continue
        for cell in CELLS:
            text = dump_cell(esp, cell)
            if "Record: CELL" not in text and "Coordinates:" not in text:
                # empty / not present
                if not text.strip() or "not found" in text.lower():
                    continue
                # sometimes still has content without Record line
                if "NAME: Name:Balmora" not in text and "Coordinates:" not in text:
                    continue
            info = parse_dump(text)
            if not info["has_cell"] and info["frmr"] == 0 and not info["names"]:
                continue
            cell_writers[cell].append((f"#{i} {plug}", info))
            for n in info["interesting"]:
                who_interest[n.lower()].append(f"#{i} {plug} @ {cell}")

    for cell in CELLS:
        writers = cell_writers.get(cell, [])
        lines.append("=" * 72)
        lines.append(f"CELL {cell} — {len(writers)} writers")
        if not writers:
            lines.append("  (none in load order)")
            lines.append("")
            continue
        # show last 12 writers
        for label, info in writers[-12:]:
            sample = ", ".join(info["interesting"][:12]) or "(no interest-name hits)"
            lines.append(
                f"  {label}: FRMR={info['frmr']} interest=[{sample}]"
            )
        last_label, last_info = writers[-1]
        lines.append(f"  >>> LAST WRITER: {last_label} (FRMR={last_info['frmr']})")
        lines.append("")

    lines.append("=" * 72)
    lines.append("KEY OBJECT -> who places (any Balmora exterior cell above)")
    lines.append("=" * 72)
    keys = sorted(
        k
        for k in who_interest
        if any(
            x in k
            for x in (
                "bath_",
                "baltol",
                "well",
                "platform",
                "gilder",
                "flora_tree_gl",
                "statue",
                "balmirak",
                "mcdagoth",
                "vg_",
            )
        )
    )
    for k in keys:
        plugs = who_interest[k]
        # unique preserving order
        seen = []
        for p in plugs:
            if p not in seen:
                seen.append(p)
        lines.append(f"{k}:")
        for p in seen[-8:]:
            lines.append(f"  {p}")
        lines.append("")

    # Explicit bathhouse / balmirak / lucewind / mcdagoth / dune / tree only presence
    lines.append("=" * 72)
    lines.append("STACK CHECK (enabled plugins matching keywords)")
    lines.append("=" * 72)
    keys2 = (
        "lucewind",
        "balmirak",
        "bathhouse",
        "gilder",
        "mcdagoth",
        "dune",
        "olob",
        "waterwork",
        "south wall",
        "entertain",
    )
    for plug in plugins:
        low = plug.lower()
        if any(k in low for k in keys2):
            idx = plugins.index(plug)
            lines.append(f"  #{idx} {plug}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    print("\n".join(lines[:80]))


if __name__ == "__main__":
    main()
