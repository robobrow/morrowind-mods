"""Quick probe: check if Bip01 bones exist in a child NIF at all."""
import struct, os

path = r"C:\Games\Morrowind mods\Mods\Children of Morrowind for BCoM and TOTSP Patch (RandomPal)\Meshes\Em_kids\1em_child_DE2.nif"

with open(path, "rb") as f:
    raw = f.read()

print(f"File size: {len(raw):,} bytes")
print(f"Header: {raw[:40]}")

# Look for ANY Bip01 string
bip_pos = raw.find(b"Bip01")
print(f"\nFirst 'Bip01' occurrence at offset: {'0x'+format(bip_pos,'X') if bip_pos != -1 else 'NOT FOUND'}")

# Check if "Foot" exists at all
foot_pos = raw.find(b"Foot")
print(f"First 'Foot' occurrence at offset: {'0x'+format(foot_pos,'X') if foot_pos != -1 else 'NOT FOUND'}")

# Check if "Bip01 R Foot" exists as raw bytes (no length prefix)
rfootraw = raw.find(b"Bip01 R Foot")
print(f"Raw 'Bip01 R Foot': {'0x'+format(rfootraw,'X') if rfootraw != -1 else 'NOT FOUND'}")

# Check with length prefix
foot_sig = struct.pack("<I", 12) + b"Bip01 R Foot"
foot_sig_pos = raw.find(foot_sig)
print(f"Length-prefixed 'Bip01 R Foot': {'0x'+format(foot_sig_pos,'X') if foot_sig_pos != -1 else 'NOT FOUND'}")

# Show all Bip01 occurrences
print(f"\nAll Bip01 occurrences:")
i = 0
count = 0
while True:
    idx = raw.find(b"Bip01", i)
    if idx == -1:
        break
    context = raw[max(0,idx-8):idx+24]
    print(f"  0x{idx:X}: {repr(context)}")
    i = idx + 1
    count += 1
    if count > 20:
        print(f"  ... (stopping after 20)")
        break

# List all files in Em_kids that have ANY Bip01 reference
print("\n\nFiles in Em_kids WITH Bip01 content:")
em_kids_dir = r"C:\Games\Morrowind mods\Mods\Children of Morrowind for BCoM and TOTSP Patch (RandomPal)\Meshes\Em_kids"
for fn in sorted(os.listdir(em_kids_dir)):
    if not fn.lower().endswith((".nif", ".xnif")):
        continue
    fpath = os.path.join(em_kids_dir, fn)
    with open(fpath, "rb") as f:
        data = f.read()
    if b"Bip01" in data:
        print(f"  {fn}")
