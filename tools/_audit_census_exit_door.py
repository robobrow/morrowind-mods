#!/usr/bin/env python3
"""Audit Census office cell for chargen captain + CharGen Exit Door."""
from __future__ import annotations

import struct
from pathlib import Path

PATHS = [
    (Path(r"C:\Games\Steam\steamapps\common\Morrowind\Data Files\Morrowind.esm"), "Vanilla"),
    (Path(r"C:\Games\Morrowind mods\Mods\Skip Tutorial\SkipTutorial1.0.esp"), "SkipTutorial"),
    (Path(r"C:\Games\Morrowind mods\Mods\lgnpc_seyda_neen_\LGNPC_SeydaNeen.esp"), "LGNPC"),
    (
        Path(
            r"C:\Games\Morrowind mods\Mods\OAAB Seyda Neen - Damp Little Squat"
            r"\Seyda Neen - Damp Little Squat.ESP"
        ),
        "SNDLS",
    ),
    (
        Path(r"C:\Games\Morrowind mods\Mods\Seyda Neen Player Home 418")
        / "Seyda Neen House 418.esp",
        "House418",
    ),
]


def read_records(data: bytes):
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


def audit(path: Path, label: str) -> None:
    if not path.is_file():
        print(f"\n===== {label}: MISSING {path} =====")
        return
    data = path.read_bytes()
    print(f"\n===== {label} ({path.name}) =====")
    found = False
    for rtype, body in read_records(data):
        if rtype != b"CELL":
            continue
        name = None
        refs: list[dict] = []
        cur = None
        for st, p in parse_subs(body):
            if st == b"NAME" and name is None:
                name = zstr(p)
            elif st == b"FRMR" and len(p) >= 4:
                if cur:
                    refs.append(cur)
                frmr = struct.unpack_from("<I", p, 0)[0]
                cur = {
                    "mast": frmr >> 24,
                    "idx": frmr & 0xFFFFFF,
                    "name": None,
                    "dele": False,
                    "dnam": None,
                    "scri": None,
                }
            elif st == b"NAME" and cur is not None and cur["name"] is None:
                cur["name"] = zstr(p)
            elif st == b"DELE" and cur is not None:
                cur["dele"] = True
            elif st == b"DNAM" and cur is not None:
                cur["dnam"] = zstr(p)
            elif st == b"ANAM" and cur is not None and cur["scri"] is None:
                # sometimes script on ref via extra; skip
                pass
        if cur:
            refs.append(cur)
        if not name or "census and excise office" not in name.lower():
            continue
        if "warehouse" in name.lower() or "attic" in name.lower():
            continue
        found = True
        print(f"CELL: {name!r}  refs={len(refs)}")
        interesting = []
        for r in refs:
            n = (r["name"] or "").lower()
            if (
                "captain" in n
                or "exit" in n
                or n.startswith("chargen")
                or (r["dnam"] and "seyda" in (r["dnam"] or "").lower())
            ):
                interesting.append(r)
        for r in interesting:
            flag = "DELE" if r["dele"] else "live"
            print(
                f"  [{flag}] mast={r['mast']} idx={r['idx']:5d} "
                f"name={r['name']!r} dest={r['dnam']!r}"
            )
        captains = [r for r in refs if (r["name"] or "").lower() == "chargen captain"]
        exits = [r for r in refs if "exit" in (r["name"] or "").lower()]
        print(f"  summary: captain refs={len(captains)} exit-named refs={len(exits)}")
        for r in captains:
            print(f"    captain dele={r['dele']} idx={r['idx']}")
    if not found:
        print("  (no Census and Excise Office cell record)")


def main() -> int:
    for path, label in PATHS:
        audit(path, label)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
