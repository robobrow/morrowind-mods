#!/usr/bin/env python3
"""Kado Bathhouse Clean — strip dirty CELL edits; keep bath interiors + Balmora door cell.

Removes non-bath CELL records from Balmora Bathhouse 1.03.esp (Suran, Dagon Fel,
Ald-ruhn, Khuul, Vivec, Mournhold, Sotha Sil, Balmora temple/Karlirah/Nerano,
extra exteriors except Balmora (-3,-2) for the entrance door).

Keeps: object defs, dialogue, NPCs (including Baltol), and:
  - Balmora, Bath House + bath house,* interiors
  - Grazelands Estate, Bath and Sauna (mod content)
  - Balmora (-3,-2) exterior (entrance door / local architecture)

Does NOT strip dirty NPC_ arrille/fargoth yet (cell pass only).

Run: python tools/kado_bathhouse_clean_cells.py
Left: below Balmora - Bathhouse - Revisited
Right: enable Clean INSTEAD of Balmora Bathhouse 1.03.esp;
       then Kado Bathhouse Lucewind Exterior Fix after Clean.
"""
from __future__ import annotations

import struct
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Games\Steam\steamapps\common\Morrowind")
MODS = Path(r"C:\Games\Morrowind mods\Mods")
SRC = MODS / "Balmora - Bathhouse - Revisited" / "Balmora Bathhouse 1.03.esp"
OUT_DIR = MODS / "Kado Bathhouse Clean (No Dirty Cells)"
OUT_ESP = "Kado Bathhouse Clean (No Dirty Cells).ESP"

# Cell NAME payloads (null-terminated latin-1), lowercased compare
KEEP_CELL_NAMES = {
    b"balmora, bath house",
    b"bath house, dressing room",
    b"bath house, pool area",
    b"bath house, shakara gra's quarters",
    b"bath house, massage and baths",
    b"grazelands estate, bath and sauna",
    b"balmora",  # exteriors — filter by coords below
}

# Only keep this exterior grid for Balmora-named exterior
KEEP_EXT_COORDS = {(-3, -2)}


def cell_name(body: bytes) -> bytes | None:
    pos = 0
    while pos + 8 <= len(body):
        st = body[pos : pos + 4]
        sz = struct.unpack_from("<I", body, pos + 4)[0]
        if st == b"NAME":
            return body[pos + 8 : pos + 8 + sz].split(b"\x00", 1)[0]
        pos += 8 + sz
    return None


def cell_ext_coords(body: bytes) -> tuple[int, int] | None:
    pos = 0
    while pos + 8 <= len(body):
        st = body[pos : pos + 4]
        sz = struct.unpack_from("<I", body, pos + 4)[0]
        pl = body[pos + 8 : pos + 8 + sz]
        if st == b"DATA" and len(pl) >= 12:
            flags = struct.unpack_from("<I", pl, 0)[0]
            if (flags & 1) == 0:  # exterior
                return struct.unpack_from("<ii", pl, 4)
            return None
        pos += 8 + sz
    return None


def keep_cell(body: bytes) -> bool:
    name = cell_name(body)
    if name is None:
        return False
    low = name.lower()
    coords = cell_ext_coords(body)
    if coords is not None:
        # exterior named Balmora
        return low == b"balmora" and coords in KEEP_EXT_COORDS
    return low in KEEP_CELL_NAMES


def build_hedr(description: str, n_records: int) -> bytes:
    payload = struct.pack("<fI", 1.3, 0)
    payload += b"Kado" + b"\x00" * 28
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR size {len(payload)}")
    return b"HEDR" + struct.pack("<I", 300) + payload


def rewrite_plugin(src: Path, out: Path) -> tuple[int, int, list[str]]:
    data = src.read_bytes()
    hdr_size = struct.unpack_from("<I", data, 4)[0]
    header_blob = data[16 : 16 + hdr_size]
    # Rebuild HEDR N_Records later; keep MAST/DATA from source after HEDR
    # Find end of HEDR in header
    if header_blob[0:4] != b"HEDR":
        raise RuntimeError("no HEDR")
    hedr_sz = struct.unpack_from("<I", header_blob, 4)[0]
    masters_blob = header_blob[8 + hedr_sz :]

    kept: list[bytes] = []
    dropped_cells: list[str] = []
    pos = 16 + hdr_size
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rsize = struct.unpack_from("<I", data, pos + 4)[0]
        flags = data[pos + 8 : pos + 16]
        body = data[pos + 16 : pos + 16 + rsize]
        rec = data[pos : pos + 16 + rsize]
        if rtype == b"CELL":
            if keep_cell(body):
                kept.append(rec)
            else:
                n = cell_name(body) or b"?"
                c = cell_ext_coords(body)
                label = n.decode("latin-1", errors="replace")
                if c:
                    label += f" {c}"
                dropped_cells.append(label)
        else:
            kept.append(rec)
        pos += 16 + rsize

    n_records = len(kept)
    desc = (
        "Bathhouse: drop dirty CELLs (keep bath interiors + Balmora (-3,-2) door). "
        "Load after Balmora Bathhouse 1.03.esp."
    )
    # This approach of full rewrite as standalone replacement is better as
    # a clean ESP that REPLACES the original — but user wants a patch after.
    # For DELE of dirty cells we can't easily "undelete" vanilla; stripping
    # means we ship a cleaned full plugin to use INSTEAD of, or we only
    # output kept cells as a "replacement" mod.
    #
    # Using cleaned full plugin content: user disables dirty cells by loading
    # cleaned ESP *instead* of original OR we replace file.
    # Spec: Kado patch after original — dirty cells from original still load
    # first; a later plugin cannot remove earlier CELL content except via DELE
    # of every FRMR (impractical) or by not using the original.
    #
    # Correct approach: cleaned ESP is a DROP-IN REPLACEMENT for Bathhouse
    # (same masters, same non-CELL records + kept CELLs). Left panel: disable
    # original plugin ESP optional, enable Kado clean — OR replace.
    #
    # We'll write a full cleaned ESP to use instead of Balmora Bathhouse 1.03.esp
    # (same folder note). Also copy as override mod.
    new_hedr = build_hedr(desc, n_records)
    new_header = new_hedr + masters_blob
    # Fix HEDR record count already in new_hedr

    out_bytes = (
        b"TES3"
        + struct.pack("<I", len(new_header))
        + struct.pack("<II", 0, 0)
        + new_header
        + b"".join(kept)
    )
    out.write_bytes(out_bytes)
    return n_records, len(dropped_cells), dropped_cells


def main() -> int:
    if not SRC.is_file():
        raise SystemExit(f"missing {SRC}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / OUT_ESP
    n_rec, n_drop, dropped = rewrite_plugin(SRC, out_path)

    (OUT_DIR / "README.txt").write_text(
        "Kado Bathhouse Clean (No Dirty Cells)\n"
        "=====================================\n\n"
        "Cleaned drop-in for Balmora Bathhouse 1.03.esp.\n\n"
        "WHY drop other-settlement CELLs:\n"
        "  Audited — Suran/Dagon Fel/Khuul/Ald-ruhn/Vivec/MH/Sotha cells are\n"
        "  empty dirty headers (0 refs), NOT compatible multi-town exteriors.\n"
        "  Empty CELL last-writes can still stomp other mods for no benefit.\n"
        "  Balmora (-2,-2) = 5 vanilla flora moves (drop; Lucewind clash risk).\n"
        "  Mournhold Sadri = 1 dirty wall touch only.\n\n"
        "KEEPS: bath interiors, Grazelands bath, Balmora (-3,-2) door cell,\n"
        "       all object/NPC/dialogue records.\n\n"
        "SETUP:\n"
        "  Left: below Bathhouse - Revisited.\n"
        "  Uncheck Balmora Bathhouse 1.03.esp; enable this ESP instead.\n"
        "  Do NOT load both.\n\n"
        "Regenerate: python tools/kado_bathhouse_clean_cells.py\n",
        encoding="utf-8",
    )
    (OUT_DIR / "DROPPED_CELLS.txt").write_text(
        "\n".join(dropped) + "\n", encoding="utf-8"
    )

    r = subprocess.run(
        [str(ROOT / "tes3cmd.exe"), "dump", "--head", str(out_path)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    print(r.stdout or r.stderr)
    print(f"Records kept: {n_rec}; CELLs dropped: {n_drop}")
    for d in dropped:
        print(f"  - {d}")
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
