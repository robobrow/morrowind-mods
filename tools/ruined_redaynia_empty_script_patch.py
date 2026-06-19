#!/usr/bin/env python3
"""
Create RuinedRedaynia_EmptyScriptFix.esp - removes empty script references
from GN - RuinedRedaynia_Dungeon_Only_DeAshlandered.ESP (Anu_R_Ghostfence and
related objects) so Warnings.txt stops reporting "Unable to find script ''".

Usage: python ruined_redaynia_empty_script_patch.py [path_to_GN_ESP]
       If no path given, searches Data Files and C:\\Games\\Morrowind mods\\Mods.
Output: C:\\Games\\Morrowind mods\\Mods\\RuinedRedaynia_EmptyScriptFix\\RuinedRedaynia_EmptyScriptFix.esp
"""
import struct
import os
import sys

SOURCE_ESP = "GN - RuinedRedaynia_Dungeon_Only_DeAshlandered.ESP"
PATCH_ESP = "RuinedRedaynia_EmptyScriptFix.esp"


def read_subrecords(data):
    pos = 0
    while pos < len(data):
        if pos + 8 > len(data):
            break
        stype = data[pos:pos+4]
        size = struct.unpack_from("<I", data, pos + 4)[0]
        if size == 0:
            size = 1
        payload = data[pos+8:pos+8+size]
        yield (stype, size, payload)
        pos += 8 + size


def script_is_empty(payload):
    """True if SCRI payload is empty or whitespace-only script name."""
    if not payload:
        return True
    name = payload.split(b"\x00")[0].strip()
    return len(name) == 0


def record_has_empty_scri(recbuf):
    for stype, size, payload in read_subrecords(recbuf):
        if stype == b"SCRI" and script_is_empty(payload):
            return True
    return False


def strip_empty_scri_subrecords(recbuf):
    """Rebuild recbuf without SCRI subrecords that have empty script name."""
    result = []
    pos = 0
    while pos < len(recbuf):
        if pos + 8 > len(recbuf):
            break
        stype = recbuf[pos:pos+4]
        size = struct.unpack_from("<I", recbuf, pos + 4)[0]
        if size == 0:
            size = 1
        payload = recbuf[pos+8:pos+8+size]
        if stype == b"SCRI" and script_is_empty(payload):
            pos += 8 + size
            continue
        result.append(recbuf[pos:pos+8+size])
        pos += 8 + size
    return b"".join(result)


def find_source_esp():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(base, "Data Files", SOURCE_ESP),
        os.path.join(r"C:\Games\Morrowind mods", "Mods", "GN - Ruined Redaynia", SOURCE_ESP),
        os.path.join(r"C:\Games\Morrowind mods", "Mods", "RuinedRedaynia", SOURCE_ESP),
    ]
    for p in candidates:
        if os.path.isfile(p):
            return p
    mods = r"C:\Games\Morrowind mods\Mods"
    if os.path.isdir(mods):
        for d in os.listdir(mods):
            full = os.path.join(mods, d, SOURCE_ESP)
            if os.path.isfile(full):
                return full
    return None


def main():
    if len(sys.argv) >= 2:
        src_path = sys.argv[1]
    else:
        src_path = find_source_esp()
    if not src_path or not os.path.isfile(src_path):
        print(f"{SOURCE_ESP} not found.")
        print("Usage: python ruined_redaynia_empty_script_patch.py [path_to_ESP]")
        sys.exit(1)

    with open(src_path, "rb") as f:
        magic = f.read(4)
        if magic != b"TES3":
            raise SystemExit("Not a TES3 plugin: " + src_path)
        hdr_size = struct.unpack("<I", f.read(4))[0]
        f.read(4)
        flags = struct.unpack("<I", f.read(4))[0]
        header_data = f.read(hdr_size)

    masters = []
    pos = 0
    while pos < len(header_data):
        if pos + 8 > len(header_data):
            break
        sub = header_data[pos:pos+4]
        sz = struct.unpack_from("<I", header_data, pos + 4)[0]
        if sz == 0:
            sz = 1
        payload = header_data[pos+8:pos+8+sz]
        if sub == b"MAST":
            name = payload.split(b"\x00")[0].decode("latin-1")
            masters.append(name)
        pos += 8 + sz
    if not masters:
        masters = ["Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm", SOURCE_ESP]
    elif SOURCE_ESP not in masters:
        masters.append(SOURCE_ESP)

    modified = []
    with open(src_path, "rb") as f:
        f.read(4)
        hdr_sz = struct.unpack("<I", f.read(4))[0]
        f.read(8)
        f.read(hdr_sz)
        while True:
            rec_hdr = f.read(16)
            if len(rec_hdr) < 16:
                break
            rtype, rlen, _, rflags = struct.unpack("<4sIIL", rec_hdr)
            recbuf = f.read(rlen)
            if len(recbuf) != rlen:
                break
            if not record_has_empty_scri(recbuf):
                continue
            new_recbuf = strip_empty_scri_subrecords(recbuf)
            modified.append((rtype, rflags, new_recbuf))

    if not modified:
        print("No records with empty script reference found. Nothing to patch.")
        sys.exit(0)

    out_dir = os.path.join(r"C:\Games\Morrowind mods", "Mods", "RuinedRedaynia_EmptyScriptFix")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, PATCH_ESP)

    out_hedr = b""
    pos = 0
    while pos < len(header_data):
        if pos + 8 > len(header_data):
            break
        sub = header_data[pos:pos+4]
        sz = struct.unpack_from("<I", header_data, pos + 4)[0]
        if sz == 0:
            sz = 1
        payload = header_data[pos+8:pos+8+sz]
        if sub == b"HEDR":
            out_hedr += sub + struct.pack("<I", sz) + payload
            pos += 8 + sz
            break
        pos += 8 + sz
    if not out_hedr.startswith(b"HEDR"):
        out_hedr = b"HEDR" + struct.pack("<I", 304) + (b"\x00" * 304)
    for m in masters:
        out_hedr += b"MAST" + struct.pack("<I", len(m) + 1) + (m.encode("latin-1") + b"\x00")
        out_hedr += b"DATA" + struct.pack("<I", 8) + (b"\x00" * 8)

    with open(out_path, "wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(out_hedr)))
        f.write(struct.pack("<I", 0))
        f.write(struct.pack("<I", 0))
        f.write(out_hedr)
        for rtype, rflags, recbuf in modified:
            f.write(rtype)
            f.write(struct.pack("<I", len(recbuf)))
            f.write(struct.pack("<I", 0))
            f.write(struct.pack("<I", rflags))
            f.write(recbuf)

    readme = os.path.join(out_dir, "README.txt")
    with open(readme, "w", encoding="utf-8") as rf:
        rf.write("Ruined Redaynia Empty Script Fix\n")
        rf.write("================================\n\n")
        rf.write("Removes empty script references from GN - RuinedRedaynia_Dungeon_Only_DeAshlandered.ESP\n")
        rf.write("(Anu_R_Ghostfence and related objects) so Warnings.txt stops reporting them.\n\n")
        rf.write("Load this plugin AFTER GN - RuinedRedaynia_Dungeon_Only_DeAshlandered.ESP.\n")

    print(f"Wrote {out_path}")
    print(f"Patched {len(modified)} record(s) (removed empty script references).")
    print(f"Mod folder: {out_dir}")
    print(f"Load {PATCH_ESP} after {SOURCE_ESP}.")


if __name__ == "__main__":
    main()
