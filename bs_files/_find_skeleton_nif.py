"""
Check all x*.nif files in CoM Em_kids for Bip01 bone content,
specifically whether they have Bip01 R Foot but lack Bip01 R Toe0.
These are the actual child skeleton NIFs that need patching.
"""
import struct, os

em_kids_dir = r"C:\Games\Morrowind mods\Mods\Children of Morrowind for BCoM and TOTSP Patch (RandomPal)\Meshes\Em_kids"

toe_sig  = struct.pack("<I", 12) + b"Bip01 R Toe0"
ltoe_sig = struct.pack("<I", 12) + b"Bip01 L Toe0"
foot_sig = struct.pack("<I", 12) + b"Bip01 R Foot"

def extract_bip(path):
    with open(path, "rb") as f:
        raw = f.read()
    bones = set()
    i = 0
    while i < len(raw) - 4:
        length = struct.unpack_from("<I", raw, i)[0]
        if 4 <= length <= 40:
            end = i + 4 + length
            if end <= len(raw):
                try:
                    s = raw[i+4:end].decode("ascii")
                    if all(32 <= ord(c) < 127 for c in s) and s.startswith("Bip01"):
                        bones.add(s)
                except Exception:
                    pass
        i += 1
    return sorted(bones)

print("=== x*.nif files in Em_kids WITH Bip01 content ===\n")
x_files_with_bones = []

for fn in sorted(os.listdir(em_kids_dir)):
    if not fn.lower().startswith("x"):
        continue
    if not fn.lower().endswith((".nif", ".kf")):
        continue
    fpath = os.path.join(em_kids_dir, fn)
    with open(fpath, "rb") as f:
        raw = f.read()
    if b"Bip01" not in raw:
        continue

    has_foot = foot_sig in raw
    has_rtoe = toe_sig in raw
    has_ltoe = ltoe_sig in raw
    bones    = extract_bip(fpath)

    print(f"  {fn}")
    print(f"    Has Bip01 R Foot: {has_foot}")
    print(f"    Has Bip01 R Toe0: {has_rtoe}")
    print(f"    Has Bip01 L Toe0: {has_ltoe}")
    print(f"    # Bip01 bones: {len(bones)}")
    if has_foot and not has_rtoe:
        print(f"    *** NEEDS PATCHING ***")
        x_files_with_bones.append(fpath)
    print()

print(f"\n{'='*60}")
print(f"Files that have Bip01 R Foot but lack Bip01 R Toe0 (need patching): {len(x_files_with_bones)}")
for p in x_files_with_bones:
    print(f"  {os.path.basename(p)}")
