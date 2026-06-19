#!/usr/bin/env python3
"""
Create FTG_Pants_VanillaBodyFix.esp - overrides _VelHand_pants_vn to use
vanilla pants body parts (common_pants_01_*) so the outfit works on all races
including Argonians (avoids NiBound crash).
"""
import struct
import os
import sys

# Vanilla body part IDs (Morrowind.esm) - UESP: common_pants_01, _a, _e, _u, _z
# Map FTG's 6 slots (g, a, k, ul, a, k) to available vanilla parts; pad to 20 bytes
def _pad(s, n=20):
    return (s.encode("latin-1") + b"\x00").ljust(n, b"\x00")[:n]

VANILLA_IDS = [
    _pad("common_pants_01"),    # groin (base)
    _pad("common_pants_01_a"),  # ankle
    _pad("common_pants_01_e"),  # knee
    _pad("common_pants_01_u"),  # upper leg
    _pad("common_pants_01_a"),  # ankle
    _pad("common_pants_01_e"),  # knee
]
assert all(len(s) == 20 for s in VANILLA_IDS)

def read_subrecords(data):
    """Yield (type, size, data) for each subrecord in data."""
    pos = 0
    while pos < len(data):
        if pos + 8 > len(data):
            break
        stype = data[pos:pos+4]
        size = struct.unpack_from("<I", data, pos + 4)[0]
        pos += 8
        if size == 0:
            size = 1  # TES3 convention
        payload = data[pos:pos+size]
        pos += size
        yield (stype, size, payload)

def find_and_patch_clot(ftg_path):
    """Read FTG.esp, find CLOT _VelHand_pants_vn, return (masters, modified record bytes) or None."""
    with open(ftg_path, "rb") as f:
        # Read TES3 header
        magic = f.read(4)
        if magic != b"TES3":
            raise SystemExit(f"Not a TES3 plugin: {ftg_path}")
        hdr_size = struct.unpack("<I", f.read(4))[0]
        f.read(4)  # unused
        flags = struct.unpack("<I", f.read(4))[0]
        header_data = f.read(hdr_size)
        # Parse masters from header (HEDR + MAST/DATA pairs)
        masters = []
        pos = 0
        while pos < len(header_data):
            if pos + 8 > len(header_data):
                break
            sub = header_data[pos:pos+4]
            sz = struct.unpack_from("<I", header_data, pos + 4)[0]
            pos += 8
            if sz == 0:
                sz = 1
            payload = header_data[pos:pos+sz]
            pos += sz
            if sub == b"MAST":
                name = payload.split(b"\x00")[0].decode("latin-1")
                masters.append(name)
        # Default masters if not found
        if not masters:
            masters = ["Morrowind.esm", "Tribunal.esm", "Bloodmoon.esm", "FTG.esp"]
        elif "FTG.esp" not in masters:
            masters.append("FTG.esp")

        # Scan records for CLOT _VelHand_pants_vn
        bnam_index = 0
        while True:
            rec_hdr = f.read(16)
            if len(rec_hdr) < 16:
                break
            rtype, rlen, _, rflags = struct.unpack("<4sIIL", rec_hdr)
            recbuf = f.read(rlen)
            if len(recbuf) != rlen:
                break
            if rtype != b"CLOT":
                continue
            # Parse subrecords to find NAME
            name_id = None
            for stype, size, payload in read_subrecords(recbuf):
                if stype == b"NAME":
                    name_id = payload.split(b"\x00")[0].decode("latin-1")
                    break
            if name_id != "_VelHand_pants_vn":
                continue
            # This is our record. Replace each BNAM with vanilla ID.
            new_parts = []
            pos = 0
            bnam_index = 0
            while pos < len(recbuf):
                if pos + 8 > len(recbuf):
                    new_parts.append(recbuf[pos:])
                    break
                stype = recbuf[pos:pos+4]
                size = struct.unpack_from("<I", recbuf, pos + 4)[0]
                if size == 0:
                    size = 1
                payload = recbuf[pos+8:pos+8+size]
                if stype == b"BNAM" and bnam_index < len(VANILLA_IDS):
                    # Replace with vanilla ID; keep same size
                    new_id = (VANILLA_IDS[bnam_index][:size]).ljust(size, b"\x00")
                    new_parts.append(stype + struct.pack("<I", size) + new_id)
                    bnam_index += 1
                else:
                    new_parts.append(recbuf[pos:pos+8+size])
                pos += 8 + size
            if bnam_index == 0:
                continue
            new_recbuf = b"".join(new_parts)
            # Rebuild record with correct length
            new_rlen = len(new_recbuf)
            new_rec = struct.pack("<4sIIL", b"CLOT", new_rlen, 0, rflags) + new_recbuf
            return (masters, header_data, new_rec)
    return None

def write_tes3_header(f, masters, header_data):
    """Write TES3 header: HEDR from original (or default), then our masters."""
    # Extract HEDR from original if present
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
        out_hedr += b"MAST"
        out_hedr += struct.pack("<I", len(m) + 1)
        out_hedr += m.encode("latin-1") + b"\x00"
        out_hedr += b"DATA"
        out_hedr += struct.pack("<I", 8)
        out_hedr += b"\x00" * 8
    f.write(b"TES3")
    f.write(struct.pack("<I", len(out_hedr)))
    f.write(struct.pack("<I", 0))
    f.write(struct.pack("<I", 0))
    f.write(out_hedr)

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # Try known mods locations
    mods_paths = [
        r"C:\Games\Morrowind mods\Mods",
        os.path.join(base, "Data Files"),
    ]
    ftg_path = None
    for mods in mods_paths:
        if not os.path.isdir(mods):
            continue
        for name in ["Fives toes guild", "Five toes guild", "FTG"]:
            cand = os.path.join(mods, name, "FTG.esp")
            if os.path.isfile(cand):
                ftg_path = cand
                break
        if ftg_path:
            break
    if not ftg_path and os.path.isfile(os.path.join(base, "Data Files", "FTG.esp")):
        ftg_path = os.path.join(base, "Data Files", "FTG.esp")
    if not ftg_path or not os.path.isfile(ftg_path):
        print("FTG.esp not found. Copy FTG.esp to Data Files or run from repo with Mods path.")
        sys.exit(1)
    result = find_and_patch_clot(ftg_path)
    if not result:
        print("CLOT _VelHand_pants_vn not found in FTG.esp")
        sys.exit(1)
    masters, header_data, new_rec = result
    out_path = os.path.join(base, "Data Files", "FTG_Pants_VanillaBodyFix.esp")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        write_tes3_header(f, masters, header_data)
        f.write(new_rec)
    print(f"Wrote {out_path}")
    print("Load this ESP after FTG.esp (e.g. position 733).")

if __name__ == "__main__":
    main()
