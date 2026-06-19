"""
Check the actual xbase_anim.nif skeleton NIF (not the KF) for toe bones.
This is the bone hierarchy NIF that all humanoid NPCs (including CoM children) use.
Also check if CoM provides its own child skeleton NIF.
"""
import struct, os

# Extract xbase_anim.nif from BSA
BSA_PATH = r"C:\Games\Steam\steamapps\common\Morrowind\Data Files\Morrowind.bsa"
OUT_DIR  = r"C:\Games\Steam\steamapps\common\Morrowind\bs_files\_vanilla_kf"
os.makedirs(OUT_DIR, exist_ok=True)

TARGETS = {
    b"meshes\\xbase_anim.nif",
    b"meshes\\xbase_anim_female.nif",
    b"meshes\\xbase_animkna.nif",
}

extracted = {}
with open(BSA_PATH, "rb") as f:
    hash_offset = struct.unpack("<I", f.read(4) and f.read(4))[0]

# Re-read properly
with open(BSA_PATH, "rb") as f:
    f.read(4)  # magic
    hash_offset  = struct.unpack("<I", f.read(4))[0]
    file_count   = struct.unpack("<I", f.read(4))[0]
    file_sizes   = []
    file_offsets = []
    for _ in range(file_count):
        sz  = struct.unpack("<I", f.read(4))[0]
        off = struct.unpack("<I", f.read(4))[0]
        file_sizes.append(sz)
        file_offsets.append(off)
    name_offsets = [struct.unpack("<I", f.read(4))[0] for _ in range(file_count)]
    names_base   = f.tell()
    names_raw    = f.read(hash_offset - (names_base - 12))
    data_base    = 12 + hash_offset + file_count * 8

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
            print(f"Extracted NIF: {name.decode()}  ({file_sizes[i]:,} bytes)")

# Check toe bones in each
def has_toe(path):
    with open(path, "rb") as f:
        raw = f.read()
    rtoe = struct.pack("<I", 12) + b"Bip01 R Toe0"
    ltoe = struct.pack("<I", 12) + b"Bip01 L Toe0"
    foot = struct.pack("<I", 12) + b"Bip01 R Foot"
    raw_rtoe = b"Bip01 R Toe0"
    return {
        "has_foot_prefixed": foot in raw,
        "has_rtoe_prefixed": rtoe in raw,
        "has_ltoe_prefixed": ltoe in raw,
        "has_rtoe_raw": raw_rtoe in raw,
        "size": len(raw)
    }

print("\n=== xbase_anim.nif (skeleton NIF) ===")
sk_path = os.path.join(OUT_DIR, "xbase_anim.nif")
if os.path.exists(sk_path):
    r = has_toe(sk_path)
    for k, v in r.items():
        print(f"  {k}: {v}")
else:
    print("  Not found")

print("\n=== xbase_animkna.nif (beast skeleton NIF) ===")
kna_path = os.path.join(OUT_DIR, "xbase_animkna.nif")
if os.path.exists(kna_path):
    r = has_toe(kna_path)
    for k, v in r.items():
        print(f"  {k}: {v}")
else:
    print("  Not found")

# Also check if CoM provides a custom skeleton NIF
print("\n=== Searching CoM for custom skeleton NIFs ===")
com_dir = r"C:\Games\Morrowind mods\Mods\Children of Morrowind for BCoM and TOTSP Patch (RandomPal)"
for root, dirs, files in os.walk(com_dir):
    for fn in files:
        if fn.lower() in {"xbase_anim.nif", "xbase_anim_female.nif", "xbase_animkna.nif"}:
            print(f"  FOUND: {os.path.join(root, fn)}")

# Also check Beast Race Upscale mod
print("\n=== Searching Beast Race Upscale for skeleton NIFs ===")
beast_dir = r"C:\Games\Morrowind mods\Mods\Beast Race Upscale For Emmas Children Of Morrowind"
if os.path.isdir(beast_dir):
    for root, dirs, files in os.walk(beast_dir):
        for fn in files:
            if b"Bip01" in open(os.path.join(root,fn),"rb").read() if fn.lower().endswith((".nif",".kf")) else False:
                print(f"  {os.path.join(root, fn)}")
