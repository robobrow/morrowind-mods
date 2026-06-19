"""
Check bones in xanim_karate.kf and anim_karate.nif vs the vanilla xbase_anim.kf bones.
This tells us exactly which 'extra' bones karate requires that children lack.
"""
import struct

def extract_all_strings(path):
    with open(path, "rb") as f:
        raw = f.read()
    strings = set()
    i = 0
    while i < len(raw) - 4:
        length = struct.unpack_from("<I", raw, i)[0]
        if 3 <= length <= 80:
            end = i + 4 + length
            if end <= len(raw):
                candidate = raw[i+4:end]
                try:
                    s = candidate.decode("ascii")
                    if all(32 <= ord(c) < 127 for c in s) and s.startswith("Bip01"):
                        strings.add(s)
                except Exception:
                    pass
        i += 1
    return sorted(strings)

# Standard humanoid bones (from vanilla xbase_anim.kf)
VANILLA_HUMANOID = {
    "Bip01", "Bip01 Head", "Bip01 Neck",
    "Bip01 Pelvis", "Bip01 Spine", "Bip01 Spine1", "Bip01 Spine2",
    "Bip01 L Clavicle", "Bip01 L UpperArm", "Bip01 L Forearm", "Bip01 L Hand",
    "Bip01 L Finger0", "Bip01 L Finger01", "Bip01 L Finger1", "Bip01 L Finger11",
    "Bip01 L Finger2", "Bip01 L Finger21", "Bip01 L Thigh", "Bip01 L Calf", "Bip01 L Foot",
    "Bip01 R Clavicle", "Bip01 R UpperArm", "Bip01 R Forearm", "Bip01 R Hand",
    "Bip01 R Finger0", "Bip01 R Finger01", "Bip01 R Finger1", "Bip01 R Finger11",
    "Bip01 R Finger2", "Bip01 R Finger21", "Bip01 R Thigh", "Bip01 R Calf", "Bip01 R Foot",
}

karate_kf  = r"C:\Games\Morrowind mods\Mods\Children of Morrowind for BCoM and TOTSP Patch (RandomPal)\Meshes\xanim_karate.kf"
karate_nif = r"C:\Games\Morrowind mods\Mods\Children of Morrowind for BCoM and TOTSP Patch (RandomPal)\Meshes\anim_karate.nif"

kf_bones  = extract_all_strings(karate_kf)
nif_bones = extract_all_strings(karate_nif)

print("=== xanim_karate.kf bones ===")
for b in kf_bones:
    marker = "  [EXTRA - not in vanilla humanoid]" if b not in VANILLA_HUMANOID else ""
    print(f"  {b}{marker}")

print(f"\nTotal: {len(kf_bones)}  |  Extra vs vanilla humanoid: {len([b for b in kf_bones if b not in VANILLA_HUMANOID])}")

print("\n=== anim_karate.nif bones ===")
for b in nif_bones:
    marker = "  [EXTRA]" if b not in VANILLA_HUMANOID else ""
    print(f"  {b}{marker}")

print(f"\nTotal: {len(nif_bones)}  |  Extra vs vanilla humanoid: {len([b for b in nif_bones if b not in VANILLA_HUMANOID])}")

print("\n=== CONCLUSION ===")
kf_extras = [b for b in kf_bones if b not in VANILLA_HUMANOID]
print(f"xanim_karate.kf requires these bones NOT present in child skeletons:")
for b in kf_extras:
    print(f"  MISSING: {b}")
if not kf_extras:
    print("  None - karate KF only uses standard humanoid bones")
