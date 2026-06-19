from pathlib import Path
from datetime import datetime

esm_path = Path(r"C:\Games\Morrowind mods\Mods\Expanded Loot - Food and Dishes\Expanded Loot.esm")
if not esm_path.exists():
    raise SystemExit(f"Missing ESM: {esm_path}")

bad = b"o_nord_cheese_comberry"
# same length (22) valid item ID known to exist in this ESM
good = b"o_imp_cheese_cake_tart"

if len(bad) != len(good):
    raise SystemExit("Replacement ID length mismatch; aborting")

raw = esm_path.read_bytes()
count_bad = raw.count(bad)
count_good = raw.count(good)

print(f"bad_id_count_before={count_bad}")
print(f"good_id_count_before={count_good}")

if count_bad != 1:
    raise SystemExit(f"Expected exactly 1 bad ID occurrence, found {count_bad}; aborting")

idx = raw.find(bad)
# safety check nearby INAM marker (item list entry subrecord)
window = raw[max(0, idx-32): idx+len(bad)+32]
if b"INAM" not in window:
    raise SystemExit("Target occurrence not near INAM subrecord; aborting")

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = esm_path.with_suffix(f".esm.hotfix_backup_{stamp}.bak")
backup_path.write_bytes(raw)
print(f"backup={backup_path}")

patched = raw.replace(bad, good)
esm_path.write_bytes(patched)

# verify
new_raw = esm_path.read_bytes()
print(f"bad_id_count_after={new_raw.count(bad)}")
print(f"good_id_count_after={new_raw.count(good)}")

if new_raw.count(bad) != 0:
    raise SystemExit("Hotfix failed: bad ID still present")

print("HOTFIX_APPLIED")
