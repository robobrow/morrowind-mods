#!/usr/bin/env python3
"""
Build mod→Nexus ID map from mo2_left_pane, nexus_id_database, readme extracts.
Merge readme sections. Output nexus_id_database additions and indices for
mlox/compact/load_order_tweaked updates. Apply directly to live docs.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

WORKSPACE = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
KADO_MODLIST = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\modlist.txt")
MO2_LEFT = WORKSPACE / "mo2_left_pane_priority_full.txt"
NEXUS_DB = WORKSPACE / "nexus_id_database.txt"
EXTRACT_ORIG = WORKSPACE / "readme_extracts.json"
EXTRACT_COMP = WORKSPACE / "readme_extracts_comprehensive.json"
MLOX = WORKSPACE / "mlox_user_suggested.txt"
COMPACT = WORKSPACE / "load_order_tweaked_compact.txt"
LOAD_TWEAKED = WORKSPACE / "load_order_tweaked.txt"

# Modlist (same as scan)
def parse_modlist(p: Path) -> list[str]:
    mods = []
    for line in open(p, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"): continue
        if "_separator" in line or line.startswith("*DLC:") or line.startswith("*Unmanaged:"): continue
        if line.startswith("+") or line.startswith("-"):
            name = line[1:].strip()
            if name and name not in mods:
                mods.append(name)
    return mods

# mo2_left_pane: "NNNN | Mod Name | ... | NexusOrCategory | ..."
def parse_mo2_left(p: Path) -> dict[str, str]:
    out = {}
    for line in open(p, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("-") or "SEP |" in line:
            continue
        parts = [x.strip() for x in line.split("|")]
        if len(parts) < 4:
            continue
        name = parts[1]
        val = parts[3]
        if re.match(r"^-?\d{4,6}$", val):
            out[name] = val
        elif re.match(r"^\d{4,6}$", val):
            out[name] = val
    return out

# nexus_id_database: "NexusID","Mod Name","Category"
def parse_nexus_db(p: Path) -> dict[str, tuple[str, str]]:
    out = {}
    for line in open(p, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or line.startswith("#") or "Format:" in line or "Add more" in line:
            continue
        m = re.match(r'"(\d+)"\s*,\s*"([^"]+)"\s*,\s*"([^"]*)"', line)
        if m:
            nid, name, cat = m.groups()
            out[name] = (nid, cat)
    return out

def load_extracts(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", errors="replace") as f:
        return json.load(f)

def main():
    mods = parse_modlist(KADO_MODLIST)
    mo2_map = parse_mo2_left(MO2_LEFT) if MO2_LEFT.exists() else {}
    db_map = parse_nexus_db(NEXUS_DB) if NEXUS_DB.exists() else {}
    comp = load_extracts(EXTRACT_COMP) if EXTRACT_COMP.exists() else []
    orig = load_extracts(EXTRACT_ORIG) if EXTRACT_ORIG.exists() else []
    comp_by_mod = {r["mod"]: r for r in comp}
    orig_by_mod = {r["mod"]: r for r in orig}

    # Build mod -> (nexus_id, category, sections)
    mod_info = {}
    for name in mods:
        nid = None
        cat = ""
        if name in mo2_map:
            nid = mo2_map[name]
        if name in db_map:
            _n, _c = db_map[name]
            nid = nid or _n
            cat = _c or cat
        c = comp_by_mod.get(name, {})
        o = orig_by_mod.get(name, {})
        if c.get("nexus_id"):
            nid = nid or c["nexus_id"]
        sections = {}
        for k, v in (c.get("sections") or {}).items():
            if v and len(v) >= 20:
                sections[k] = v
        for k, v in (o.get("sections") or {}).items():
            if v and len(v) >= 20 and (k not in sections or len(v) > len(sections.get(k, ""))):
                sections[k] = v
        mod_info[name] = {"nexus_id": nid, "category": cat, "sections": sections}

    # Stats
    with_nid = sum(1 for m in mod_info.values() if m["nexus_id"])
    with_sec = sum(1 for m in mod_info.values() if m["sections"])
    print(f"Mods: {len(mods)} | With Nexus ID: {with_nid} | With sections: {with_sec}")

    # 1) Nexus ID database additions: mods with Nexus ID not yet in DB
    db_entries = set()
    for line in open(NEXUS_DB, encoding="utf-8", errors="replace"):
        m = re.search(r'"(\d+)"\s*,\s*"([^"]+)"', line)
        if m:
            db_entries.add((m.group(1), m.group(2)))
    additions = []
    for name, info in mod_info.items():
        nid = info["nexus_id"]
        if not nid:
            continue
        if (nid, name) in db_entries:
            continue
        if any(name == nm for (_, nm) in db_entries):
            continue
        cat = info["category"] or "General"
        additions.append(f'"{nid}","{name}","{cat}"')
    add_path = WORKSPACE / "nexus_id_database_additions.txt"
    with open(add_path, "w", encoding="utf-8") as f:
        f.write("\n".join(additions))
    print(f"Nexus DB additions: {len(additions)} -> {add_path}")

    # 2) Write manifest for manual review / apply
    manifest = []
    for name, info in mod_info.items():
        manifest.append({
            "mod": name,
            "nexus_id": info["nexus_id"],
            "category": info["category"],
            "section_keys": list(info["sections"].keys()),
            "has_req": "REQUIREMENTS" in info["sections"],
            "has_con": "CONFLICTS" in info["sections"],
            "has_comp": "COMPATIBILITY" in info["sections"],
            "has_lo": "LOAD ORDER" in info["sections"],
        })
    with open(WORKSPACE / "fill_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print("Wrote fill_manifest.json")

if __name__ == "__main__":
    main()
