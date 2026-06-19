from pathlib import Path

roots = [
    Path(r"C:\Games\Morrowind mods\Mods"),
    Path(r"C:\Games\Steam\steamapps\common\Morrowind\Data Files"),
]
needles = [
    b"begin PMM_Golemn_Summon_Scr",
    b"PMM_Golemn_Summon_Scr",
]

hits = []
seen = set()
for root in roots:
    if not root.exists():
        continue
    for path in root.rglob("*"):
        if path.suffix.lower() not in {".esp", ".esm"}:
            continue
        key = str(path).lower()
        if key in seen:
            continue
        seen.add(key)
        try:
            data = path.read_bytes()
        except Exception:
            continue

        found = []
        for n in needles:
            if n in data:
                found.append(n.decode("ascii", "ignore"))
        if found:
            hits.append((path, found))

print(f"TOTAL_HITS={len(hits)}")
for p, found in sorted(hits, key=lambda x: str(x[0]).lower()):
    print(f"\n{p}")
    for f in found:
        print(f"  {f}")
