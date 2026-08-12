#!/usr/bin/env python3
"""Kado Bardic + Entertainers Interop (global innkeepers).

ESP: topic 'stage a performance' with Choice 200/201/202 (outside EE 0-90 / Bardic 1-4).
No Actor filter — MWSE infoFilter limits to innkeepers.

MWSE (same mod):
  - addTopic on load
  - show fork only for innkeepers
  - hide 'give a performance' / 'entertain the patrons' until player picks a path
    this conversation (prevents Choice loops at every EE inn)

Run: python tools/kado_bardic_entertainers_interop.py
Load AFTER BardicInspiration.esp + Entertainers Expanded.esp
"""
from __future__ import annotations

import struct
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"
BARDIC = MODS / "Bardic Inspiration" / "BardicInspiration.esp"
OUT_DIR = MODS / "Kado Bardic Entertainers Interop"
OUT_ESP = "Kado Bardic Entertainers Interop.ESP"

MASTERS = [
    ("Morrowind.esm", DATA / "Morrowind.esm"),
    ("Tribunal.esm", DATA / "Tribunal.esm"),
    ("Bloodmoon.esm", DATA / "Bloodmoon.esm"),
    ("BardicInspiration.esp", BARDIC),
]

TOPIC_STAGE = b"stage a performance\x00"
CH_BARD, CH_EE, CH_BYE = 200, 201, 202
INFO_DATA = bytes.fromhex("0000000000000000ffffff00")
CHOICE_SCVR = b"01500"


def sub(stype: bytes, payload: bytes) -> bytes:
    return stype + struct.pack("<I", len(payload)) + payload


def build_hedr(description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += b"Kado" + b"\x00" * 28
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR {len(payload)}")
    return b"HEDR" + struct.pack("<I", 300) + payload


def build_header(n_records: int) -> bytes:
    desc = (
        "Global innkeeper fork: stage a performance Choice 200=bardic lute, "
        "201=Entertainers variety, 202=bye. MWSE gates topics to stop Choice loops."
    )
    out = build_hedr(desc, n_records)
    for name, path in MASTERS:
        mb = name.encode("latin-1") + b"\x00"
        size = path.stat().st_size if path.is_file() else 0
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack("<Q", size)
    return out


def make_dial(name: bytes, dial_type: int = 0) -> bytes:
    body = sub(b"NAME", name) + sub(b"DATA", bytes([dial_type]))
    return b"DIAL" + struct.pack("<I", len(body)) + struct.pack("<II", 0, 0) + body


def make_info(
    inam: bytes,
    *,
    pnam: bytes,
    nnam: bytes,
    response: bytes,
    result: bytes,
    choice_eq: int | None = None,
) -> bytes:
    body = b""
    body += sub(b"INAM", inam)
    body += sub(b"PNAM", pnam)
    body += sub(b"NNAM", nnam)
    body += sub(b"DATA", INFO_DATA)
    # No ONAM — global; MWSE infoFilter restricts to innkeepers
    if choice_eq is not None:
        body += sub(b"SCVR", CHOICE_SCVR)
        body += sub(b"INTV", struct.pack("<i", choice_eq))
    body += sub(b"NAME", response)
    body += sub(b"BNAM", result)
    return b"INFO" + struct.pack("<I", len(body)) + struct.pack("<II", 0, 0) + body


def write_mwse() -> None:
    """Copy CharGen-safe main.lua from tools sidecar (do not embed stale Lua)."""
    mwse = OUT_DIR / "MWSE" / "mods" / "kado" / "bardicEntertainersInterop"
    mwse.mkdir(parents=True, exist_ok=True)
    src = Path(__file__).with_name("kado_bardic_entertainers_interop_main.lua")
    if not src.is_file():
        raise SystemExit(f"missing MWSE source: {src}")
    (mwse / "main.lua").write_text(src.read_text(encoding="utf-8"), encoding="utf-8")


def main() -> int:
    for name, path in MASTERS:
        if not path.is_file():
            raise SystemExit(f"missing {name}")

    id_offer = b"9001707209990000200\x00"
    id_bard = b"9001707209990000201\x00"
    id_ee = b"9001707209990000202\x00"
    id_bye = b"9001707209990000203\x00"

    offer_result = (
        f'Choice "Bardic lute - sing/play as a bard" {CH_BARD} '
        f'"Other entertainment (dance, juggle, jokes...)" {CH_EE} '
        f'"Never mind" {CH_BYE}\r\n'
    ).encode("latin-1")

    records = [
        make_dial(TOPIC_STAGE, 0),
        make_info(
            id_offer,
            pnam=b"\x00",
            nnam=id_bard,
            response=b"How do you want to perform for my patrons?\x00",
            result=offer_result,
        ),
        make_info(
            id_bard,
            pnam=id_offer,
            nnam=id_ee,
            response=(
                b"A traveling bard with a lute, then. Ask me about give a "
                b"performance to book the set.\x00"
            ),
            result=b'AddTopic, "give a performance"\r\nGoodbye\r\n',
            choice_eq=CH_BARD,
        ),
        make_info(
            id_ee,
            pnam=id_bard,
            nnam=id_bye,
            response=(
                b"Variety acts it is - dance, juggle, jokes, and the like. "
                b"Ask me about entertain the patrons.\x00"
            ),
            result=b'AddTopic, "entertain the patrons"\r\nGoodbye\r\n',
            choice_eq=CH_EE,
        ),
        make_info(
            id_bye,
            pnam=id_ee,
            nnam=b"\x00",
            response=b"Suit yourself.\x00",
            result=b"Goodbye\r\n",
            choice_eq=CH_BYE,
        ),
    ]

    header = build_header(len(records))
    tes3 = (
        b"TES3"
        + struct.pack("<I", len(header))
        + struct.pack("<II", 0, 0)
        + header
    )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / OUT_ESP
    out_path.write_bytes(tes3 + b"".join(records))
    write_mwse()

    (OUT_DIR / "README.txt").write_text(
        "Kado Bardic Entertainers Interop\n"
        "==========================================================\n\n"
        "GLOBAL for innkeepers/publicans (not Bacola-only anymore).\n\n"
        "Topic: stage a performance\n"
        "  Choice 200  Bardic lute\n"
        "  Choice 201  Entertainers variety (dance/juggle/jokes...)\n"
        "  Choice 202  Never mind\n\n"
        "MWSE hides 'give a performance' and 'entertain the patrons' until you\n"
        "pick a path for that NPC (prevents global Choice loops). Route clears\n"
        "when you talk to a different NPC.\n\n"
        "Performance topics are blocked/hidden for non-innkeepers and during\n"
        "CharGen (Gravius). The ESP fork has no class filter — skipping filters\n"
        "in CharGen softlocked dialogue on Choice.\n\n"
        "Does not edit Bardic/EE INFO ids, journals, or Choice 1-90.\n\n"
        "Left: below Bardic Inspiration (+ Entertainers Expanded).\n"
        "Right: AFTER BardicInspiration.esp (and EE).\n"
        "Requires MWSE (ships MWSE/mods/kado/bardicEntertainersInterop).\n\n"
        "Regenerate: python tools/kado_bardic_entertainers_interop.py\n",
        encoding="utf-8",
    )

    r = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--head", str(out_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    print(r.stdout or r.stderr)
    print(f"Wrote {out_path}")
    print(f"Wrote MWSE under {OUT_DIR / 'MWSE'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
