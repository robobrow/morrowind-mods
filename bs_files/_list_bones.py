import struct

def extract_bip_strings(path):
    with open(path, "rb") as f:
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
                    if all(32 <= ord(c) < 127 for c in s) and (s.startswith("Bip01") or s.startswith("Bone")):
                        bones.add(s)
                except Exception:
                    pass
        i += 1
    return sorted(bones)

vanilla_path = r"C:\Games\Steam\steamapps\common\Morrowind\bs_files\_vanilla_kf\xbase_anim.kf"
ac_path      = r"C:\Games\Morrowind mods\Mods\Animation Compilation\Meshes\xbase_anim.kf"
kna_vanilla  = r"C:\Games\Steam\steamapps\common\Morrowind\bs_files\_vanilla_kf\xbase_animkna.kf"
kna_ac       = r"C:\Games\Morrowind mods\Mods\Animation Compilation\Meshes\xbase_animKnA.kf"

vanilla = extract_bip_strings(vanilla_path)
ac      = extract_bip_strings(ac_path)
kna_v   = extract_bip_strings(kna_vanilla)
kna_a   = extract_bip_strings(kna_ac)

print("=== ALL bones in VANILLA xbase_anim.kf ===")
for b in vanilla:
    print(" ", b)

print()
print("Has Bip01 R Toe0:", "Bip01 R Toe0" in vanilla)
print("Has Bip01 L Toe0:", "Bip01 L Toe0" in vanilla)
print("Has Tail bones:  ", [b for b in vanilla if "Tail" in b])

print()
print("=== xbase_anim.kf: AC extras vs vanilla ===")
extras = sorted(set(ac) - set(vanilla))
print("Extra in AC:", extras if extras else "none")
removed = sorted(set(vanilla) - set(ac))
print("Removed in AC:", removed if removed else "none")

print()
print("=== ALL bones in VANILLA xbase_animKnA.kf (beast) ===")
for b in kna_v:
    print(" ", b)

print()
print("=== xbase_animKnA.kf: AC extras vs vanilla ===")
kna_extras  = sorted(set(kna_a) - set(kna_v))
kna_removed = sorted(set(kna_v) - set(kna_a))
print("Extra in AC:", kna_extras if kna_extras else "none")
print("Removed in AC:", kna_removed if kna_removed else "none")
