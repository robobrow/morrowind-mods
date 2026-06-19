"""
QUARANTINED_DO_NOT_RUN_PATCH_XBASE_ANIM_TOE_BONES.py
====================================================
QUARANTINED FILE - DO NOT RUN.

This script previously generated malformed xbase animation skeleton NIFs
in MO2 overwrite and caused severe startup animation failures.

Original purpose (retained for forensic reference only):
Adds empty NiNode entries for "Bip01 R Toe0" and "Bip01 L Toe0" into
xbase_anim.nif and xbase_anim_female.nif, outputting to the MO2 overwrite
folder so they take priority over the vanilla BSA versions.

This fixes:
  "NiAnimation Error: Object 'Bip01 R Toe0' not found in NiAnimation"
when animations built from the KnA (beast) skeleton (like CoM's xanim_karate.kf)
are applied to humanoid NPCs that use the standard xbase_anim.nif skeleton.

Strategy (confirmed from forum research):
  - Add EMPTY NiNode (no keyframe data needed)
  - Attach as child of the matching Foot node
  - The engine only needs the bone to EXIST for the name lookup to succeed
  - Does not affect existing adult NPC animations (vanilla xbase_anim.kf
    never references these bones, so they will simply be unused for adults)
"""

import os
import shutil
import struct

# Source: "Fix those bastard rope fences" mod — highest-priority override of
# xbase_anim.nif above BSA.  We patch THIS version so its rope fence changes
# are preserved, then write to overwrite (highest of all).
SOURCE_DIR = r"C:\Games\Morrowind mods\Mods\Fix those bastard rope fences\meshes"

# Output: MO2 overwrite/Meshes  (wins over all mods and BSA)
OVERWRITE_MESHES = r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\overwrite\Meshes"

TARGET_FILES = [
    "xbase_anim.nif",
    "xbase_anim_female.nif",
    # xbase_animkna.nif already has toe bones natively — skip
]

# Toe bones to add: (new_bone_name, parent_bone_name)
TOE_ADDITIONS = [
    (b"Bip01 R Toe0", b"Bip01 R Foot"),
    (b"Bip01 L Toe0", b"Bip01 L Foot"),
]


def make_ninode_block(name_bytes):
    """
    Build binary data for a minimal NiNode block in NIF 4.0.0.2.
    Includes the block-type string prefix.
    """
    buf = bytearray()
    # Block type: "NiNode" (6 chars, length-prefixed)
    buf += struct.pack("<I", 6) + b"NiNode"
    # Name (length-prefixed)
    buf += struct.pack("<I", len(name_bytes)) + name_bytes
    # ExtraData ref: -1 (none)
    buf += struct.pack("<i", -1)
    # Controller ref: -1 (none)
    buf += struct.pack("<i", -1)
    # Flags: 0x000E (standard bone node)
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


def patch_skeleton_nif(raw, additions):
    """
    Add multiple (new_name, parent_name) NiNode pairs to a skeleton NIF.
    Returns patched bytearray, or raises ValueError with explanation.
    """
    raw = bytearray(raw)

    NINODE_TYPE = struct.pack("<I", 6) + b"NiNode"

    # NIF 4.0.0.2 header: line ending at first 0x0A,
    # then uint32 version (0x04000002), then uint32 num_blocks
    newline_pos    = raw.index(0x0A)
    num_blocks_pos = newline_pos + 1 + 4  # skip 4-byte version field

    # Process each addition
    for (new_name, parent_name) in additions:
        # Check if already present
        new_name_sig    = struct.pack("<I", len(new_name)) + new_name
        parent_name_sig = struct.pack("<I", len(parent_name)) + parent_name
        parent_block_sig = NINODE_TYPE + parent_name_sig

        if new_name_sig in raw:
            print(f"    {new_name.decode()} already present, skipping")
            continue

        num_blocks = struct.unpack_from("<I", raw, num_blocks_pos)[0]
        new_block_index = num_blocks

        # Find parent NiNode block
        parent_pos = raw.find(parent_block_sig)
        if parent_pos == -1:
            raise ValueError(f"Parent bone '{parent_name.decode()}' not found")

        # Navigate to num_children field in the parent block
        # After type string (4+6=10) and name string (4+len(parent_name)):
        after_name_pos = parent_pos + 10 + 4 + len(parent_name)

        # Fixed NiAVObject fields: ExtraData(4) + Controller(4) + Flags(2) +
        #   Translation(12) + Rotation(36) + Scale(4) + Velocity(12) = 74
        AV_FIXED = 74
        num_props_pos = after_name_pos + AV_FIXED

        num_props = struct.unpack_from("<I", raw, num_props_pos)[0]
        if num_props > 256:
            raise ValueError(f"Suspicious num_props={num_props} at parent block")

        has_bbox_pos = num_props_pos + 4 + num_props * 4
        has_bbox     = struct.unpack_from("<I", raw, has_bbox_pos)[0]
        if has_bbox not in (0, 1):
            raise ValueError(f"Suspicious has_bbox={has_bbox}")
        bbox_extra = 68 if has_bbox else 0

        num_children_pos = has_bbox_pos + 4 + bbox_extra
        num_children     = struct.unpack_from("<I", raw, num_children_pos)[0]
        if num_children > 1024:
            raise ValueError(f"Suspicious num_children={num_children}")

        children_start = num_children_pos + 4
        children_end   = children_start + num_children * 4

        # Validate existing child refs
        for i in range(num_children):
            ref = struct.unpack_from("<i", raw, children_start + i * 4)[0]
            if ref < -1 or ref >= num_blocks:
                raise ValueError(f"Child ref {ref} out of range at child #{i}")

        # Splice in: increment num_blocks, increment num_children,
        #   append new child index, append new NiNode block
        patched = bytearray()
        patched += raw[:num_blocks_pos]
        patched += struct.pack("<I", num_blocks + 1)
        patched += raw[num_blocks_pos + 4 : num_children_pos]
        patched += struct.pack("<I", num_children + 1)
        patched += raw[children_start : children_end]
        patched += struct.pack("<I", new_block_index)
        patched += raw[children_end:]
        patched += make_ninode_block(new_name)

        raw = patched
        print(f"    Added {new_name.decode()} as child of {parent_name.decode()} (block #{new_block_index})")

    return bytes(raw)


def main():
    print("QUARANTINED FILE - DO NOT RUN: QUARANTINED_DO_NOT_RUN_PATCH_XBASE_ANIM_TOE_BONES.py")
    print("This script is disabled by design to prevent accidental xbase skeleton corruption.")
    return 1

    os.makedirs(OVERWRITE_MESHES, exist_ok=True)

    for filename in TARGET_FILES:
        src  = os.path.join(SOURCE_DIR, filename.lower())
        out  = os.path.join(OVERWRITE_MESHES, filename)

        if not os.path.exists(src):
            print(f"[SKIP] {filename}: source not found at {src}")
            continue

        print(f"\n[Processing] {filename}")

        with open(src, "rb") as f:
            raw = f.read()

        try:
            patched = patch_skeleton_nif(raw, TOE_ADDITIONS)
        except ValueError as e:
            print(f"  [ERROR] {e}")
            continue

        # Back up existing overwrite version if present
        if os.path.exists(out):
            bak = out + ".bak"
            if not os.path.exists(bak):
                shutil.copy2(out, bak)
                print(f"  Backed up existing overwrite -> {bak}")

        with open(out, "wb") as f:
            f.write(patched)

        size_before = len(raw)
        size_after  = len(patched)
        print(f"  Written: {out}")
        print(f"  Size: {size_before:,} -> {size_after:,} bytes (+{size_after - size_before})")

    print("\n=== Done ===")
    print(f"Patched skeleton NIFs written to: {OVERWRITE_MESHES}")
    print("MO2 will load these from overwrite, overriding BSA versions.")
    print()
    print("Verify by opening a patched NIF in NifSkope:")
    print("  Bip01 R Foot -> Bip01 R Toe0 (empty NiNode)")
    print("  Bip01 L Foot -> Bip01 L Toe0 (empty NiNode)")


if __name__ == "__main__":
    main()
