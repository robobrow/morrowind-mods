from pathlib import Path
import struct

def find_obj_in_plugins(obj_ids, plugins):
    """Return {obj_id: [(plugin, cell, refcount_hint)]} for CELL placements referencing NAME=obj_id"""
    results = {o: [] for o in obj_ids}
    for pp in plugins:
        try:
            data = Path(pp).read_bytes()
        except Exception:
            continue
        # quick reject
        if not any(o.encode("latin1") in data for o in obj_ids):
            continue
        i = 0
        while i + 16 <= len(data):
            t = data[i:i+4]
            size = struct.unpack_from("<I", data, i+4)[0]
            if t == b"CELL" and 0 < size < 5_000_000:
                body = data[i+16:i+16+size]
                j = 0
                cell = ""
                # collect object names after FRMR
                objs = []
                while j + 8 <= len(body):
                    st = body[j:j+4]
                    ss = struct.unpack_from("<I", body, j+4)[0]
                    if ss < 0 or j + 8 + ss > len(body):
                        break
                    payload = body[j+8:j+8+ss]
                    if st == b"NAME" and not cell:
                        cell = payload.split(b"\x00")[0].decode("latin1", "replace")
                    elif st == b"NAME":
                        oid = payload.split(b"\x00")[0].decode("latin1", "replace")
                        objs.append(oid)
                    j += 8 + ss
                # Seyda-ish cells
                cl = cell.lower()
                seyda = ("seyda" in cl) or (cell == "")  # exterior may be empty name; check grid later
                for o in obj_ids:
                    if o in objs and ("seyda" in cl or "bitter" in cl or cell.startswith("-") or True):
                        # filter to seyda related if possible
                        if "seyda" in cl or cell in ("",) or "Bitter" in cell:
                            results[o].append((Path(pp).name, cell, objs.count(o)))
                        elif any(x in cl for x in ("seyda",)):
                            results[o].append((Path(pp).name, cell, objs.count(o)))
            i += 16 + size if size > 0 else i + 1
    return results

# Build list of LO plugins with paths
lo = [l.strip() for l in Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt").read_text(encoding="utf-8", errors="replace").splitlines() if l.strip() and not l.startswith("#")]
mods = Path(r"C:\Games\Morrowind mods\Mods")
esp_map = {}
for p in list(mods.rglob("*.esp")) + list(mods.rglob("*.ESP")) + list(mods.rglob("*.esm")):
    esp_map.setdefault(p.name.lower(), p)

paths = [esp_map[n.lower()] for n in lo if n.lower() in esp_map]
print("plugins resolved", len(paths), "/", len(lo))

objs = ["flora_bc_moss_16", "terrain_rock_bc_18"]
# Scan only plugins that contain the string - faster
hits = {o: [] for o in objs}
for pp in paths:
    data = Path(pp).read_bytes()
    present = [o for o in objs if o.encode("ascii") in data]
    if not present:
        continue
    # parse cells for placements
    i = 0
    while i + 16 <= len(data):
        t = data[i:i+4]
        size = struct.unpack_from("<I", data, i+4)[0]
        if t == b"CELL" and 0 < size < 5_000_000:
            body = data[i+16:i+16+size]
            j = 0
            cell = ""
            grid = None
            objs_here = []
            while j + 8 <= len(body):
                st = body[j:j+4]
                ss = struct.unpack_from("<I", body, j+4)[0]
                if ss < 0 or j + 8 + ss > len(body):
                    break
                payload = body[j+8:j+8+ss]
                if st == b"NAME" and not cell and b"\x00" in payload[:80]:
                    cell = payload.split(b"\x00")[0].decode("latin1", "replace")
                elif st == b"NAME":
                    objs_here.append(payload.split(b"\x00")[0].decode("latin1", "replace"))
                elif st == b"DATA" and ss >= 12 and grid is None:
                    # exterior: flags + grid x,y
                    flags = struct.unpack_from("<I", payload, 0)[0]
                    if flags & 1 == 0 and ss >= 12:
                        gx, gy = struct.unpack_from("<ii", payload, 4)
                        grid = (gx, gy)
                j += 8 + ss
            for o in present:
                c = objs_here.count(o)
                if c:
                    # Seyda Neen exteriors roughly (-2,-9) region
                    seyda_grids = {(-2,-9),(-1,-9),(-2,-10),(-1,-10),(-3,-9),(-3,-10),(0,-9),(-2,-8),(-1,-8)}
                    is_seyda = "seyda" in cell.lower() or (grid in seyda_grids if grid else False)
                    if is_seyda or "seyda" in Path(pp).name.lower() or "damp" in Path(pp).name.lower():
                        hits[o].append((Path(pp).name, cell or str(grid), c, grid))
                    elif grid and abs(grid[0])<=5 and -12 <= grid[1] <= -6:
                        hits[o].append((Path(pp).name, cell or str(grid), c, grid))
        i += 16 + size if size > 0 else i + 1

for o, lst in hits.items():
    print(f"\n=== {o} ({len(lst)} cell hits near Seyda) ===")
    # dedupe by plugin
    by = {}
    for name, cell, c, grid in lst:
        by.setdefault(name, []).append((cell, c, grid))
    for name, cells in sorted(by.items()):
        print(f"  {name}")
        for cell, c, grid in cells[:8]:
            print(f"    x{c} in {cell} grid={grid}")
