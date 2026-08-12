#!/usr/bin/env python3
"""Kado Balmirak (-3,-2) Edge Delete.

DELE all Balmirak-local refs in Balmora (-3,-2) — west-edge spill onto
Lucewind town (Clagius / Heddvild / Fighters face: b_21, b_27, steps, clutter).

Also clears Balmirak's east canal local in the same cell.

Does not touch Balmirak hill cells (-4,-2) etc. Master DELEs in Balmirak remain;
Lucewind already re-adds the shells it wants (b_21/b_27/etc.).

Run: python tools/kado_balmirak_m3_m2_edge_delete.py
Load AFTER MOBalmirak3.esp (before or after Lucewind is fine).
"""
from __future__ import annotations

import struct
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"

BAL = MODS / "Balmirak" / "MOBalmirak3.esp"
OUT_DIR = MODS / "Kado Balmirak (-3_-2) Edge Delete"
OUT_ESP = "Kado Balmirak (-3_-2) Edge Delete.ESP"

MASTERS = [
    ("Morrowind.esm", DATA / "Morrowind.esm"),
    ("Tribunal.esm", DATA / "Tribunal.esm"),
    ("Bloodmoon.esm", DATA / "Bloodmoon.esm"),
    ("MOBalmirak3.esp", BAL),
]
BAL_MAST = 4

CX, CY = -3, -2
CELL_NAME = b"Balmora\x00"
CELL_DATA = struct.pack("<Iii", 0x0002, CX, CY)


def sub(stype: bytes, payload: bytes) -> bytes:
    return stype + struct.pack("<I", len(payload)) + payload


def pack_frmr(mast_idx: int, obj_idx: int) -> bytes:
    return struct.pack("<I", ((mast_idx & 0xFF) << 24) | (obj_idx & 0xFFFFFF))


def zstr(b: bytes) -> str:
    return b.split(b"\x00", 1)[0].decode("latin-1", "replace")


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


def collect_locals(path: Path) -> list[tuple[int, str, tuple[float, float, float] | None]]:
    """Return (obj_idx, name, xyz) for Balmirak mast=0 locals in (-3,-2)."""
    out: list[tuple[int, str, tuple[float, float, float] | None]] = []
    for rtype, body in read_records(path):
        if rtype != b"CELL":
            continue
        data = None
        refs: list[dict] = []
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
        if not data or (data[0] & 1) or data[1] != CX or data[2] != CY:
            continue
        for r in refs:
            if r["dele"] or not r["name"]:
                continue
            mast = r["frmr"] >> 24
            idx = r["frmr"] & 0xFFFFFF
            if mast != 0:
                continue
            out.append((idx, r["name"], r["xyz"]))
        return out
    return out


def build_hedr(description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += b"Kado" + b"\x00" * 28
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR {len(payload)}")
    return b"HEDR" + struct.pack("<I", 300) + payload


def build_header(n_records: int, n_deles: int) -> bytes:
    desc = (
        f"DELE {n_deles} Balmirak locals in Balmora (-3,-2) west-edge spill "
        f"(Clagius/Heddvild/Fighters face). Keeps Balmirak hill cells."
    )
    out = build_hedr(desc, n_records)
    for name, path in MASTERS:
        mb = name.encode("latin-1") + b"\x00"
        size = path.stat().st_size if path.is_file() else 0
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack("<Q", size)
    return out


def main() -> int:
    if not BAL.is_file():
        raise SystemExit(f"missing {BAL}")
    for _, path in MASTERS:
        if not path.is_file():
            raise SystemExit(f"missing {path}")

    locals_ = collect_locals(BAL)
    if not locals_:
        raise SystemExit("no Balmirak locals in (-3,-2)")

    body = b""
    body += sub(b"NAME", CELL_NAME)
    body += sub(b"DATA", CELL_DATA)
    body += sub(b"NAM0", struct.pack("<I", len(locals_)))
    for obj_idx, name, _xyz in sorted(locals_, key=lambda t: t[0]):
        body += sub(b"FRMR", pack_frmr(BAL_MAST, obj_idx))
        body += sub(b"NAME", name.encode("latin-1") + b"\x00")
        body += sub(b"DELE", struct.pack("<I", 0))

    cell = b"CELL" + struct.pack("<I", len(body)) + struct.pack("<II", 0, 0) + body
    header = build_header(1, len(locals_))
    tes3 = (
        b"TES3"
        + struct.pack("<I", len(header))
        + struct.pack("<II", 0, 0)
        + header
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / OUT_ESP
    out_path.write_bytes(tes3 + cell)

    man = [
        f"Kado Balmirak (-3_-2) Edge Delete — {len(locals_)} locals",
        "",
        f"{'idx':>4}  {'X':>8}  {'Y':>8}  name",
    ]
    for obj_idx, name, xyz in sorted(locals_, key=lambda t: t[0]):
        if xyz:
            man.append(f"{obj_idx:4d}  {xyz[0]:8.1f}  {xyz[1]:8.1f}  {name}")
        else:
            man.append(f"{obj_idx:4d}  {'—':>8}  {'—':>8}  {name}")
    (OUT_DIR / "DELETE_MANIFEST.txt").write_text("\n".join(man) + "\n", encoding="utf-8")

    (OUT_DIR / "README.txt").write_text(
        "Kado Balmirak (-3_-2) Edge Delete\n"
        "==================================\n\n"
        f"Deletes {len(locals_)} Balmirak-local refs in Balmora (-3,-2).\n"
        "Removes west-edge spill onto Lucewind town (Clagius, Heddvild,\n"
        "Fighters guild face — including ex_hlaalu_b_21 #10).\n\n"
        "Balmirak hill / canal cells (-4,-2), (-4,-3), etc. untouched.\n\n"
        "Left: below Balmirak / with other Kado Balmirak-Lucewind DELE mods.\n"
        "Right: AFTER MOBalmirak3.esp.\n\n"
        "Note: underscore in (-3_-2) avoids Wrye Mash exclusion-group commas.\n\n"
        "Regenerate: python tools/kado_balmirak_m3_m2_edge_delete.py\n",
        encoding="utf-8",
    )

    meta = OUT_DIR / "meta.ini"
    if not meta.is_file():
        meta.write_text(
            "[General]\ngameName=Morrowind\nmodid=0\nversion=\nnewestVersion=\n"
            "category=0\nnexusFileStatus=1\ninstallationFile=\n"
            "repository=Nexus\nignoredVersion=\ncomments=\nnotes=\n"
            "nexusDescription=\nurl=\nhasCustomURL=false\nlastNexusQuery=\n"
            "lastNexusUpdate=\nnexusLastModified=\nconverted=false\n"
            "validated=false\ncolor=@Variant(\\0\\0\\0\\x43\\0\\xff\\xff\\0\\0\\0\\0\\0\\0\\0\\0)\n"
            "tracked=0\n\n[installedFiles]\nsize=0\n",
            encoding="utf-8",
        )

    r = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--head", str(out_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    print(r.stdout or r.stderr)
    print(f"DELE {len(locals_)} Balmirak locals")
    for obj_idx, name, xyz in sorted(locals_, key=lambda t: t[0]):
        xs = f"({xyz[0]:.0f},{xyz[1]:.0f})" if xyz else "—"
        print(f"  #{obj_idx} {name} {xs}")
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
