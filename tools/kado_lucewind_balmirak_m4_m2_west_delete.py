#!/usr/bin/env python3
"""Kado: DELE Lucewind locals west of Brevur in Balmora (-4,-2).

Clears Lucewind rocks/walls/clutter/flora/windows that spill onto Balmirak's
hill path (stairs, wall_up, overlook, buildings).

Cut: X <= -25200 (keeps Lucewind Brevur statue set ~X -25006 and plaza side).
Locals only this pass — shared master terrain/building stomps deferred.

Run: python tools/kado_lucewind_balmirak_m4_m2_west_delete.py
Load after: Balmora Lucewind.ESP (next to other Kado Lucewind DELE patches).
"""
from __future__ import annotations

import struct
import subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"

LUCE = MODS / "Lucewind - Balmora" / "Balmora Lucewind.ESP"
OUT_DIR = MODS / "Kado Lucewind Balmirak (-4_-2) West Delete"
OUT_ESP = "Kado Lucewind Balmirak (-4_-2) West Delete.ESP"

MASTERS = [
    ("Morrowind.esm", DATA / "Morrowind.esm"),
    ("Tribunal.esm", DATA / "Tribunal.esm"),
    ("Bloodmoon.esm", DATA / "Bloodmoon.esm"),
    ("Balmora Lucewind.ESP", LUCE),
]
LUCEWIND_MAST_IDX = 4

CX, CY = -4, -2
X_CUT = -25200.0  # inclusive: west of / on Brevur line kept east

# Never delete these even if somehow west of cut
KEEP_NAME_SUBSTR = (
    "statuebrevur",
    "statue_brevur",
    "brevur",
)

CELL_NAME = b"Balmora\x00"
# Match Lucewind/vanilla (-4,-2) — Has_Water (0x2) like nearby cells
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


def collect_west_locals(path: Path) -> list[tuple[int, str, tuple[float, float, float]]]:
    """Return (obj_idx, name, xyz) for Lucewind mast=0 locals in (-4,-2) with X <= cut."""
    out: list[tuple[int, str, tuple[float, float, float]]] = []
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
            if r["dele"] or r["xyz"] is None or not r["name"]:
                continue
            mast = r["frmr"] >> 24
            idx = r["frmr"] & 0xFFFFFF
            if mast != 0:
                continue
            if r["xyz"][0] > X_CUT:
                continue
            low = r["name"].lower().replace(" ", "")
            if any(k in low for k in KEEP_NAME_SUBSTR):
                continue
            out.append((idx, r["name"], r["xyz"]))
    out.sort(key=lambda t: (t[2][0], t[2][1], t[0]))
    return out


def kind(name: str) -> str:
    n = name.lower()
    if "terrain" in n or "rock" in n:
        return "terrain/rock"
    if "wall" in n or "izi_b_wall" in n or "decal" in n:
        return "wall/decal"
    if "izi_b_but" in n or "buttress" in n:
        return "buttress"
    if "win" in n:
        return "window"
    if "flora" in n or "tree" in n or "root" in n or "kanet" in n:
        return "flora"
    if "step" in n or "dstep" in n:
        return "steps"
    if "door" in n or "trapdoor" in n:
        return "door"
    if "light" in n or "lantern" in n:
        return "light"
    if "furn" in n or "crate" in n or "urn" in n or "basket" in n or "sack" in n:
        return "clutter"
    return "other"


def build_hedr(description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += b"Kado" + b"\x00" * 28
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR payload size {len(payload)} != 300")
    return b"HEDR" + struct.pack("<I", 300) + payload


def build_header(n_records: int, n_deles: int) -> bytes:
    desc = (
        f"DELE {n_deles} Lucewind locals in Balmora (-4,-2) with X<={int(X_CUT)} "
        f"(west of Brevur). Clears hill spill onto Balmirak path. Keeps Brevur statues."
    )
    out = build_hedr(desc, n_records)
    for name, path in MASTERS:
        mb = name.encode("latin-1") + b"\x00"
        size = path.stat().st_size if path.is_file() else 0
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack("<Q", size)
    return out


def build_cell(deletes: list[tuple[int, str, tuple[float, float, float]]]) -> bytes:
    body = b""
    body += sub(b"NAME", CELL_NAME)
    body += sub(b"DATA", CELL_DATA)
    body += sub(b"NAM0", struct.pack("<I", len(deletes)))
    for obj_idx, name, _xyz in deletes:
        nb = name.encode("latin-1") + b"\x00"
        body += sub(b"FRMR", pack_frmr(LUCEWIND_MAST_IDX, obj_idx))
        body += sub(b"NAME", nb)
        body += sub(b"DELE", struct.pack("<I", 0))
    return b"CELL" + struct.pack("<I", len(body)) + struct.pack("<II", 0, 0) + body


def main() -> int:
    if not LUCE.is_file():
        raise SystemExit(f"missing {LUCE}")
    for _, path in MASTERS:
        if not path.is_file():
            raise SystemExit(f"missing master {path}")

    deletes = collect_west_locals(LUCE)
    if not deletes:
        raise SystemExit("no west locals found — abort")

    kinds: dict[str, int] = defaultdict(int)
    for _i, name, _xyz in deletes:
        kinds[kind(name)] += 1

    header = build_header(1, len(deletes))
    tes3 = (
        b"TES3"
        + struct.pack("<I", len(header))
        + struct.pack("<II", 0, 0)
        + header
    )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / OUT_ESP
    out_path.write_bytes(tes3 + build_cell(deletes))

    # Manifest for audits
    man = OUT_DIR / "DELETE_MANIFEST.txt"
    mlines = [
        f"Kado Lucewind Balmirak (-4_-2) West Delete — {len(deletes)} refs",
        f"Cut: X <= {X_CUT}  Cell: ({CX},{CY})",
        f"Kinds: {dict(sorted(kinds.items(), key=lambda x: -x[1]))}",
        "",
        f"{'idx':>6}  {'X':>8}  {'Y':>8}  {'Z':>7}  name",
    ]
    for obj_idx, name, xyz in deletes:
        mlines.append(
            f"{obj_idx:6d}  {xyz[0]:8.1f}  {xyz[1]:8.1f}  {xyz[2]:7.1f}  {name}"
        )
    man.write_text("\n".join(mlines) + "\n", encoding="utf-8")

    (OUT_DIR / "README.txt").write_text(
        "Kado Lucewind Balmirak (-4_-2) West Delete\n"
        "===========================================\n\n"
        f"Deletes {len(deletes)} Lucewind-local refs in Balmora (-4,-2) with "
        f"X <= {int(X_CUT)} (west of Brevur statues).\n\n"
        "Purpose: clear Lucewind rocks/walls/clutter/flora/windows from Balmirak's\n"
        "hill path (stairs, wall_up, overlook, buildings).\n\n"
        "KEEP: Lucewind Brevur statue set (~X -25006) and plaza/Nalcarya seam east of cut.\n"
        "DEFERRED: shared master terrain/building stomps (playtest first).\n\n"
        f"Kinds this build: {dict(sorted(kinds.items(), key=lambda x: -x[1]))}\n\n"
        "Left: below Lucewind - Balmora (with other Kado Lucewind DELE mods).\n"
        "Right: after Balmora Lucewind.ESP.\n\n"
        "Note: underscore in (-4_-2) avoids Wrye Mash exclusion-group commas.\n\n"
        "Regenerate: python tools/kado_lucewind_balmirak_m4_m2_west_delete.py\n"
        "Manifest: DELETE_MANIFEST.txt\n",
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
    print(f"Deletes: {len(deletes)}")
    print(f"Kinds: {dict(sorted(kinds.items(), key=lambda x: -x[1]))}")
    print(f"Wrote {out_path}")
    print(f"Manifest {man}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
