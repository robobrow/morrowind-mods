"""
patch_child_toe_bone.py  (v2 - pure binary patcher)
----------------------------------------------------
Adds an empty NiNode "Bip01 R Toe0" as a child of "Bip01 R Foot" in
CoM child skeleton NIFs (NIF format 4.0.0.2).

This satisfies the animation controller lookup without needing any actual
keyframe data in the KF files. The engine just needs the bone to EXIST.

Fixes: "NiAnimation Error: Object 'Bip01 R Toe0' not found in NiAnimation"
       "Unable to LayerActivate for AnimGroup Idle7/8/9 for CLONE 1em_child_*"

Modifies files IN-PLACE. Backups saved as <file>.bak before modification.
"""

import os
import shutil
import struct

TARGET_DIRS = [
    r"C:\Games\Morrowind mods\Mods\Children of Morrowind for BCoM and TOTSP Patch (RandomPal)\Meshes\Em_kids",
    r"C:\Games\Morrowind mods\Mods\Landscape Overhaul for The White Wolf of Lokken Mountain\Meshes\Em_kids",
]

# Signatures to search for in raw NIF bytes
# NIF 4.0.0.2 stores strings as uint32 length + chars (no null terminator)
NINODE_TYPE    = struct.pack("<I", 6) + b"NiNode"          # "\x06\x00\x00\x00NiNode"
FOOT_NAME      = struct.pack("<I", 12) + b"Bip01 R Foot"   # "\x0c\x00\x00\x00Bip01 R Foot"
TOE_NAME_BYTES = struct.pack("<I", 12) + b"Bip01 R Toe0"   # quick presence check

FOOT_BLOCK_SIG = NINODE_TYPE + FOOT_NAME


def build_toe_ninode():
    """
    Minimal NiNode binary block for "Bip01 R Toe0" — NIF 4.0.0.2 layout.
    Includes the block-type prefix string (required by the engine block table).
    """
    buf = bytearray()
    # Block type: "NiNode"
    buf += NINODE_TYPE
    # Name: "Bip01 R Toe0"
    buf += TOE_NAME_BYTES
    # ExtraData ref: -1 (none)
    buf += struct.pack("<i", -1)
    # Controller ref: -1 (none)
    buf += struct.pack("<i", -1)
    # Flags: 0x000E (standard bone node flags)
    buf += struct.pack("<H", 0x000E)
    # Translation (x, y, z) = 0, 0, 0
    buf += struct.pack("<fff", 0.0, 0.0, 0.0)
    # Rotation 3x3 identity (row-major)
    buf += struct.pack("<fffffffff", 1.0, 0.0, 0.0,
                                     0.0, 1.0, 0.0,
                                     0.0, 0.0, 1.0)
    # Scale = 1.0
    buf += struct.pack("<f", 1.0)
    # Velocity (x, y, z) = 0, 0, 0
    buf += struct.pack("<fff", 0.0, 0.0, 0.0)
    # NumProperties = 0
    buf += struct.pack("<I", 0)
    # HasBoundingBox = 0
    buf += struct.pack("<I", 0)
    # NumChildren = 0
    buf += struct.pack("<I", 0)
    # NumEffects = 0
    buf += struct.pack("<I", 0)
    return bytes(buf)


def patch_nif(nif_path):
    """
    Returns: "patched", "already_present", "no_foot", or "error: <msg>"
    """
    with open(nif_path, "rb") as f:
        raw = bytearray(f.read())

    # Quick pre-checks
    if TOE_NAME_BYTES in raw:
        return "already_present"
    if FOOT_BLOCK_SIG not in raw:
        return "no_foot"

    # ── Header ───────────────────────────────────────────────────────────────
    # Line 1: "NetImmerse File Format, Version 4.0.0.2\n"
    newline_pos = raw.index(0x0A)
    num_blocks_pos = newline_pos + 1
    num_blocks = struct.unpack_from("<I", raw, num_blocks_pos)[0]
    new_block_index = num_blocks   # appended at the end -> index = current count

    # ── Locate Foot NiNode block ─────────────────────────────────────────────
    foot_pos = raw.find(FOOT_BLOCK_SIG)
    # foot_pos -> start of type string (4+6=10 bytes) then name string (4+12=16 bytes)
    after_name_pos = foot_pos + 10 + 16

    # Fixed-size NiAVObject fields after the name:
    #   ExtraData(4) + Controller(4) + Flags(2) + Translation(12) +
    #   Rotation(36) + Scale(4) + Velocity(12) = 74 bytes
    AV_FIXED = 4 + 4 + 2 + 12 + 36 + 4 + 12  # = 74

    num_props_pos = after_name_pos + AV_FIXED
    num_props = struct.unpack_from("<I", raw, num_props_pos)[0]
    if num_props > 256:
        return f"error: suspicious num_props={num_props} at 0x{num_props_pos:X}"

    # Skip properties array + HasBoundingBox flag
    has_bbox_pos  = num_props_pos + 4 + num_props * 4
    has_bbox      = struct.unpack_from("<I", raw, has_bbox_pos)[0]
    if has_bbox not in (0, 1):
        return f"error: suspicious has_bbox={has_bbox} at 0x{has_bbox_pos:X}"

    # BoundingBox in NIF 4.0.0.2: active(4) + unknown(4) + center(12) + axes(36) + extent(12) = 68
    # But has_bbox is the full bool — if 0 the box data is absent
    bbox_extra = 68 if has_bbox else 0

    num_children_pos = has_bbox_pos + 4 + bbox_extra
    num_children     = struct.unpack_from("<I", raw, num_children_pos)[0]
    if num_children > 1024:
        return f"error: suspicious num_children={num_children} at 0x{num_children_pos:X}"

    children_start = num_children_pos + 4
    children_end   = children_start + num_children * 4

    # Sanity-check existing child refs
    for i in range(num_children):
        ref = struct.unpack_from("<i", raw, children_start + i * 4)[0]
        if ref < -1 or ref >= num_blocks:
            return f"error: child ref {ref} out of range (block #{i})"

    # ── Build patched file ───────────────────────────────────────────────────
    patched = bytearray()

    # Everything before num_blocks field
    patched += raw[:num_blocks_pos]
    # Incremented num_blocks
    patched += struct.pack("<I", num_blocks + 1)
    # Everything between end of num_blocks and num_children field
    patched += raw[num_blocks_pos + 4 : num_children_pos]
    # Incremented num_children
    patched += struct.pack("<I", num_children + 1)
    # Existing children array unchanged
    patched += raw[children_start : children_end]
    # New child: toe node index appended at end of children list
    patched += struct.pack("<I", new_block_index)
    # Rest of original file (after old children array)
    patched += raw[children_end:]
    # Appended toe NiNode block
    patched += build_toe_ninode()

    with open(nif_path, "wb") as f:
        f.write(patched)

    return "patched"


def main():
    results = {"patched": [], "already_present": [], "no_foot": [], "error": []}

    for directory in TARGET_DIRS:
        if not os.path.isdir(directory):
            print(f"[WARN] Directory not found: {directory}")
            continue

        nif_files = sorted(
            os.path.join(directory, fn)
            for fn in os.listdir(directory)
            if fn.lower().startswith("1em_child") and fn.lower().endswith((".nif", ".xnif"))
        )

        print(f"\n[DIR] {directory}")
        print(f"  Found {len(nif_files)} candidate files")

        for nif_path in nif_files:
            fname = os.path.basename(nif_path)

            bak_path = nif_path + ".bak"
            if not os.path.exists(bak_path):
                shutil.copy2(nif_path, bak_path)

            result = patch_nif(nif_path)

            if result == "patched":
                print(f"  [PATCHED]      {fname}")
                results["patched"].append(nif_path)
            elif result == "already_present":
                print(f"  [ALREADY OK]   {fname}")
                results["already_present"].append(nif_path)
            elif result == "no_foot":
                results["no_foot"].append(nif_path)  # clothing/hair — expected
            else:
                print(f"  [ERROR]        {fname}  -> {result}")
                results["error"].append((nif_path, result))
                shutil.copy2(bak_path, nif_path)  # restore on error

    print("\n" + "=" * 60)
    print("SUMMARY")
    print(f"  Patched:            {len(results['patched'])}")
    print(f"  Already had bone:   {len(results['already_present'])}")
    print(f"  No foot (skipped):  {len(results['no_foot'])}  (clothing/hair NIFs)")
    print(f"  Errors:             {len(results['error'])}")
    if results["error"]:
        print("\n  Error details:")
        for path, err in results["error"]:
            print(f"    {os.path.basename(path)}: {err}")
    print("=" * 60)
    print("Backups: <file>.bak  |  To revert: copy .bak -> .nif")


if __name__ == "__main__":
    main()
