#!/usr/bin/env python3
"""Kado Bathhouse vs Lucewind exterior fix for Balmora (-3,-2).

Loads AFTER Kado Bathhouse Clean (No Dirty Cells).ESP (drop-in for stock
Balmora Bathhouse 1.03.esp — do not enable stock when using Clean).

Undoes Bathhouse stomps on Lucewind:

1. DELE all Bathhouse-local refs in (-3,-2) (door, b_15, rocks, steps, etc.)
2. Restore Lucewind transforms for masters Bathhouse moved:
     32689 terrain_rock_wg_17, 32713 wall_up_02, 32721 buttress_04
3. Undelete masters Bathhouse DELE'd (copy full ref from Lucewind):
     32712 wall_up_01, 32793 win_01, 41159 dsteps_03, 41482 lightpost

Does not touch Bathhouse interiors. Does not edit (-2,-2) flora.

Run: python tools/kado_bathhouse_lucewind_exterior_fix.py
"""
from __future__ import annotations

import struct
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
DATA = ROOT / "Data Files"

# Prefer Clean drop-in; fall back to stock if Clean missing (dev only).
BATH_CLEAN = (
    MODS
    / "Kado Bathhouse Clean (No Dirty Cells)"
    / "Kado Bathhouse Clean (No Dirty Cells).ESP"
)
BATH_STOCK = MODS / "Balmora - Bathhouse - Revisited" / "Balmora Bathhouse 1.03.esp"
BATH = BATH_CLEAN if BATH_CLEAN.is_file() else BATH_STOCK
BATH_MASTER_NAME = BATH.name
LUCE = MODS / "Lucewind - Balmora" / "Balmora Lucewind.ESP"
OUT_DIR = MODS / "Kado Bathhouse Lucewind Exterior Fix"
OUT_ESP = "Kado Bathhouse Lucewind Exterior Fix.ESP"

MASTERS = [
    ("Morrowind.esm", DATA / "Morrowind.esm"),
    ("Tribunal.esm", DATA / "Tribunal.esm"),
    ("Bloodmoon.esm", DATA / "Bloodmoon.esm"),
    ("Balmora Lucewind.ESP", LUCE),
    (BATH_MASTER_NAME, BATH),
]
MW_MAST = 1
BATH_MAST = 5

CX, CY = -3, -2
CELL_NAME = b"Balmora\x00"
CELL_DATA = struct.pack("<Iii", 0x0002, CX, CY)

# Masters Bathhouse moved or deleted — restore from Lucewind only if Lucewind keeps them live
RESTORE_CANDIDATES = {32689, 32713, 32721, 32712, 32793, 41159, 41482}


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
        yield i, st, body[i + 8 : i + 8 + ss]
        i += 8 + ss


def find_cell_body(path: Path, cx: int, cy: int) -> bytes | None:
    for rtype, body in read_records(path):
        if rtype != b"CELL":
            continue
        data = None
        for _off, st, p in parse_subs(body):
            if st == b"DATA" and data is None and len(p) >= 12:
                data = struct.unpack_from("<Iii", p, 0)
                break
        if data and (data[0] & 1) == 0 and data[1] == cx and data[2] == cy:
            return body
    return None


def extract_ref_blocks(body: bytes) -> dict[int, bytes]:
    """Map obj_idx -> raw subrecord bytes for each FRMR block (mast ignored)."""
    # Collect (start, frmr_value) then slice
    starts: list[tuple[int, int]] = []
    for off, st, p in parse_subs(body):
        if st == b"FRMR" and len(p) >= 4:
            starts.append((off, struct.unpack_from("<I", p, 0)[0]))
    blocks: dict[int, bytes] = {}
    for i, (off, frmr) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(body)
        obj_idx = frmr & 0xFFFFFF
        blocks[obj_idx] = body[off:end]
    return blocks


def list_bath_locals(body: bytes) -> list[tuple[int, str]]:
    out = []
    cur_idx = None
    cur_name = None
    cur_dele = False
    cur_mast = None
    # Keep bath entrance door so interiors stay reachable
    KEEP_LOCAL_NAMES = {"ex_velothi_loaddoor_02"}

    def flush():
        nonlocal cur_idx, cur_name, cur_dele, cur_mast
        if cur_idx is not None and cur_mast == 0 and not cur_dele and cur_name:
            if cur_name.lower() not in KEEP_LOCAL_NAMES:
                out.append((cur_idx, cur_name))
        cur_idx = cur_name = None
        cur_dele = False
        cur_mast = None

    for _off, st, p in parse_subs(body):
        if st == b"FRMR" and len(p) >= 4:
            flush()
            frmr = struct.unpack_from("<I", p, 0)[0]
            cur_mast = frmr >> 24
            cur_idx = frmr & 0xFFFFFF
            cur_name = None
            cur_dele = False
        elif st == b"NAME" and cur_idx is not None and cur_name is None:
            cur_name = zstr(p)
        elif st == b"DELE" and cur_idx is not None:
            cur_dele = True
    flush()
    return out


def rewrite_frmr_mast(block: bytes, mast_idx: int) -> bytes:
    """Rewrite first FRMR in block to use mast_idx (same obj idx)."""
    out = b""
    first = True
    i = 0
    while i + 8 <= len(block):
        st = block[i : i + 4]
        ss = struct.unpack_from("<I", block, i + 4)[0]
        p = block[i + 8 : i + 8 + ss]
        if st == b"FRMR" and first and len(p) >= 4:
            obj = struct.unpack_from("<I", p, 0)[0] & 0xFFFFFF
            p = pack_frmr(mast_idx, obj)
            first = False
        # Skip DELE if present (we're restoring)
        if st == b"DELE":
            i += 8 + ss
            continue
        out += st + struct.pack("<I", len(p)) + p
        i += 8 + ss
    return out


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
        "Undo Bathhouse (-3,-2) stomps on Lucewind: DELE bath locals; restore "
        "moved/deleted Lucewind masters (wall_up, buttress, rock, steps, light)."
    )
    out = build_hedr(desc, n_records)
    for name, path in MASTERS:
        mb = name.encode("latin-1") + b"\x00"
        size = path.stat().st_size if path.is_file() else 0
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        out += b"DATA" + struct.pack("<I", 8) + struct.pack("<Q", size)
    return out


def ref_is_dele(block: bytes) -> bool:
    for _off, st, _p in parse_subs(block):
        if st == b"DELE":
            return True
    return False


def main() -> int:
    for _, path in MASTERS:
        if not path.is_file():
            raise SystemExit(f"missing {path}")

    bath_body = find_cell_body(BATH, CX, CY)
    luce_body = find_cell_body(LUCE, CX, CY)
    if not bath_body or not luce_body:
        raise SystemExit("missing (-3,-2) CELL in Bathhouse or Lucewind")

    bath_locals = list_bath_locals(bath_body)
    luce_blocks = extract_ref_blocks(luce_body)

    restore_idx = []
    skipped = []
    for obj_idx in sorted(RESTORE_CANDIDATES):
        if obj_idx not in luce_blocks:
            skipped.append((obj_idx, "missing in Lucewind"))
            continue
        if ref_is_dele(luce_blocks[obj_idx]):
            skipped.append((obj_idx, "Lucewind also DELE - leave deleted"))
            continue
        restore_idx.append(obj_idx)

    if not restore_idx and not bath_locals:
        raise SystemExit("nothing to fix")

    # Build CELL: restores first (so they exist), then DELE bath locals
    body = b""
    body += sub(b"NAME", CELL_NAME)
    body += sub(b"DATA", CELL_DATA)
    n_refs = len(restore_idx) + len(bath_locals)
    body += sub(b"NAM0", struct.pack("<I", n_refs))

    restore_names = []
    for obj_idx in restore_idx:
        block = rewrite_frmr_mast(luce_blocks[obj_idx], MW_MAST)
        body += block
        name = "?"
        for _off, st, p in parse_subs(block):
            if st == b"NAME":
                name = zstr(p)
                break
        restore_names.append((obj_idx, name))

    for obj_idx, name in bath_locals:
        body += sub(b"FRMR", pack_frmr(BATH_MAST, obj_idx))
        body += sub(b"NAME", name.encode("latin-1") + b"\x00")
        body += sub(b"DELE", struct.pack("<I", 0))

    cell = b"CELL" + struct.pack("<I", len(body)) + struct.pack("<II", 0, 0) + body
    header = build_header(1)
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
        "Kado Bathhouse Lucewind Exterior Fix",
        f"Cell (-3,-2): restore {len(restore_idx)} Lucewind masters; "
        f"DELE {len(bath_locals)} Bathhouse locals",
        "",
        "RESTORED (from Lucewind, MW mast):",
    ]
    for obj_idx, name in restore_names:
        man.append(f"  {obj_idx}  {name}")
    if skipped:
        man.append("")
        man.append("SKIPPED:")
        for obj_idx, why in skipped:
            man.append(f"  {obj_idx}  {why}")
    man.append("")
    man.append("DELETED Bathhouse locals:")
    for obj_idx, name in bath_locals:
        man.append(f"  {obj_idx}  {name}")
    (OUT_DIR / "DELETE_MANIFEST.txt").write_text("\n".join(man) + "\n", encoding="utf-8")

    (OUT_DIR / "README.txt").write_text(
        "Kado Bathhouse Lucewind Exterior Fix\n"
        "===================================\n\n"
        f"Masters Bathhouse content from: {BATH_MASTER_NAME}\n"
        "Use with Kado Bathhouse Clean (No Dirty Cells) — leave stock\n"
        "Balmora Bathhouse 1.03.esp UNCHECKED on Bathhouse - Revisited.\n\n"
        "Undoes Bathhouse exterior stomps on Lucewind in Balmora (-3,-2):\n"
        "  - DELE Bathhouse locals (velothi door, b_15, rocks, steps, canals...)\n"
        "  - Restore Lucewind master positions for wall_up/buttress/rock\n"
        "  - Undelete masters Bathhouse removed but Lucewind kept "
        "(win, dsteps, lightpost)\n\n"
        "Bathhouse interiors unchanged. (-2,-2) flora moves not touched.\n"
        "NOTE: removing Bathhouse exterior locals also removes the Bathhouse "
        "exterior door — interiors remain reachable only if another door exists "
        "or you re-add a surgical door later.\n\n"
        "Left: below Bathhouse Clean.\n"
        "Right: AFTER Kado Bathhouse Clean (No Dirty Cells).ESP "
        "(and after Lucewind).\n\n"
        "Regenerate: python tools/kado_bathhouse_lucewind_exterior_fix.py\n",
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
    print(f"Restored {len(restore_idx)} masters; DELE {len(bath_locals)} bath locals")
    if skipped:
        print("Skipped:", skipped)
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
