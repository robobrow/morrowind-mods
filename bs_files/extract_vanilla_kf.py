"""
Extract vanilla xbase_anim*.kf files from Morrowind.bsa
and compare bone lists against Animation Compilation versions.
"""

import struct
import os

BSA_PATH = r"C:\Games\Steam\steamapps\common\Morrowind\Data Files\Morrowind.bsa"
OUT_DIR  = r"C:\Games\Steam\steamapps\common\Morrowind\bs_files\_vanilla_kf"
AC_DIR   = r"C:\Games\Morrowind mods\Mods\Animation Compilation\Meshes"

TARGETS = {
    b"meshes\\xbase_anim.kf",
    b"meshes\\xbase_anim_female.kf",
    b"meshes\\xbase_animkna.kf",
}

os.makedirs(OUT_DIR, exist_ok=True)

# ── Extract from BSA ─────────────────────────────────────────────────────────
print("=== Extracting from Morrowind.bsa ===")
extracted = {}

with open(BSA_PATH, "rb") as f:
    magic        = f.read(4)
    hash_offset  = struct.unpack("<I", f.read(4))[0]
    file_count   = struct.unpack("<I", f.read(4))[0]
    print(f"BSA: magic={magic}  entries={file_count}")

    file_sizes   = []
    file_offsets = []
    for _ in range(file_count):
        sz  = struct.unpack("<I", f.read(4))[0]
        off = struct.unpack("<I", f.read(4))[0]
        file_sizes.append(sz)
        file_offsets.append(off)

    name_offsets = [struct.unpack("<I", f.read(4))[0] for _ in range(file_count)]

    names_base = f.tell()
    names_raw  = f.read(hash_offset - (names_base - 12))

    data_base = 12 + hash_offset + file_count * 8

    for i in range(file_count):
        ns   = name_offsets[i]
        ne   = names_raw.index(b"\x00", ns)
        name = names_raw[ns:ne]
        if name.lower() in TARGETS:
            base_name = os.path.basename(name.decode("ascii"))
            out_path  = os.path.join(OUT_DIR, base_name)
            with open(BSA_PATH, "rb") as fb:
                fb.seek(data_base + file_offsets[i])
                data = fb.read(file_sizes[i])
            with open(out_path, "wb") as fo:
                fo.write(data)
            extracted[base_name.lower()] = out_path
            print(f"  Extracted: {name.decode()}  ({file_sizes[i]:,} bytes)")

if not extracted:
    print("  ERROR: Could not find target KF files in BSA!")
    raise SystemExit(1)


# ── Bone string extractor ─────────────────────────────────────────────────────
def extract_bone_names(kf_path):
    """
    Extract all NIF-style length-prefixed strings from a KF file
    that look like bone names (ASCII, printable, 4-64 chars).
    Returns a sorted set of strings.
    """
    with open(kf_path, "rb") as f:
        raw = f.read()

    bones = set()
    i = 0
    while i < len(raw) - 4:
        length = struct.unpack_from("<I", raw, i)[0]
        if 3 <= length <= 64:
            end = i + 4 + length
            if end <= len(raw):
                candidate = raw[i+4:end]
                try:
                    s = candidate.decode("ascii")
                    if all(32 <= ord(c) < 127 for c in s):
                        # Filter to bone-like names: start with Bip01, contain space or alpha
                        if s.startswith("Bip01") or s.startswith("Bone"):
                            bones.add(s)
                except (UnicodeDecodeError, ValueError):
                    pass
        i += 1
    return bones


# ── Compare ──────────────────────────────────────────────────────────────────
print("\n=== Bone Comparison: Vanilla vs Animation Compilation ===\n")

kf_names = ["xbase_anim.kf", "xbase_anim_female.kf", "xbase_animKnA.kf"]

for kf_name in kf_names:
    vanilla_path = os.path.join(OUT_DIR, kf_name.lower()) if kf_name.lower() in extracted else \
                   extracted.get(kf_name.lower())

    # Handle capitalisation variance
    if not vanilla_path:
        for k in extracted:
            if k.lower() == kf_name.lower():
                vanilla_path = extracted[k]
                break

    ac_path = os.path.join(AC_DIR, kf_name)

    if not vanilla_path or not os.path.exists(vanilla_path):
        print(f"[SKIP] {kf_name}: vanilla not found")
        continue
    if not os.path.exists(ac_path):
        print(f"[SKIP] {kf_name}: AC version not found")
        continue

    vanilla_bones = extract_bone_names(vanilla_path)
    ac_bones      = extract_bone_names(ac_path)

    only_in_vanilla = sorted(vanilla_bones - ac_bones)
    only_in_ac      = sorted(ac_bones - vanilla_bones)
    in_both         = sorted(vanilla_bones & ac_bones)

    print(f"{'─'*60}")
    print(f"  {kf_name}")
    print(f"  Vanilla bones: {len(vanilla_bones)}   AC bones: {len(ac_bones)}")
    print(f"{'─'*60}")

    if only_in_ac:
        print(f"  EXTRA in AC (not in vanilla) [{len(only_in_ac)}]:")
        for b in only_in_ac:
            print(f"    + {b}")
    else:
        print("  No extra bones in AC version")

    if only_in_vanilla:
        print(f"  REMOVED in AC (in vanilla, not in AC) [{len(only_in_vanilla)}]:")
        for b in only_in_vanilla:
            print(f"    - {b}")
    else:
        print("  No bones removed vs vanilla")

    print()

print("Done.")
