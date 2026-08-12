#!/usr/bin/env python3
"""Scan plugins for chargen captain DELE and CharGen Exit Door destination edits."""
from __future__ import annotations

import struct
from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")
OUT = Path(r"C:\Games\Steam\steamapps\common\Morrowind\bs files\CENSUS_FORCEGREETING_SCAN_2026_07_21.txt")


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


def main() -> int:
    lines: list[str] = []
    dele_captain: list[str] = []
    exit_door: list[str] = []

    esps = list(MODS.rglob("*.esp")) + list(MODS.rglob("*.ESP")) + list(MODS.rglob("*.esm"))
    # dedupe by resolve
    seen = set()
    uniq = []
    for p in esps:
        r = str(p.resolve()).lower()
        if r in seen:
            continue
        seen.add(r)
        uniq.append(p)

    for esp in uniq:
        try:
            data = esp.read_bytes()
        except OSError:
            continue
        if (
            b"chargen captain" not in data
            and b"CharGen Exit Door" not in data
            and b"chargen door exit" not in data
        ):
            continue
        for rtype, body in read_records(data):
            if rtype != b"CELL":
                continue
            cell_name = None
            cur = None

            def flush():
                nonlocal cur
                if not cur or not cur["name"]:
                    cur = None
                    return
                n = cur["name"].lower()
                if cur["dele"] and n == "chargen captain":
                    dele_captain.append(
                        f"DELE captain  cell={cell_name!r}  file={esp.name}"
                    )
                if n in ("chargen exit door", "chargen door exit"):
                    exit_door.append(
                        f"EXIT DOOR  cell={cell_name!r}  dele={cur['dele']}  "
                        f"dest={cur['dnam']!r}  file={esp.name}"
                    )
                cur = None

            for st, p in parse_subs(body):
                if st == b"NAME" and cell_name is None:
                    cell_name = zstr(p)
                elif st == b"FRMR" and len(p) >= 4:
                    flush()
                    frmr = struct.unpack_from("<I", p, 0)[0]
                    cur = {
                        "name": None,
                        "dele": False,
                        "dnam": None,
                        "mast": frmr >> 24,
                        "idx": frmr & 0xFFFFFF,
                    }
                elif st == b"NAME" and cur is not None and cur["name"] is None:
                    cur["name"] = zstr(p)
                elif st == b"DELE" and cur is not None:
                    cur["dele"] = True
                elif st == b"DNAM" and cur is not None:
                    cur["dnam"] = zstr(p)
            flush()

    lines.append("Census ForceGreeting investigation scan")
    lines.append("=" * 60)
    lines.append("")
    lines.append("DELE chargen captain:")
    lines.extend(dele_captain or ["  (none found)"])
    lines.append("")
    lines.append("CharGen Exit Door / chargen door exit edits:")
    lines.extend(exit_door or ["  (none found)"])
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
