#!/usr/bin/env python3
"""
Apply nexus_fetch_results/*.txt to live docs. Replace CHECKED with fetched descriptions.
Maps: fill_need_nexus (plugin->mod) + nexus_id_database (mod->id) + nexus_fetch_results (id->desc).

Note format: "[.esp name] from Nexus NNNNN ([Nexus mod name]). [desc]"
  - Keeps .esp name so we remember which file was chosen when a mod has multiple options/patches.
  - Keeps Nexus mod name since Nexus page title may differ from .esp filename.
  - For optional/patch ESPs from a larger mod, use: "[.esp] — optional file from Nexus NNNNN ([mod name]). [context]. [desc]"
  - Never delete existing correct data; only replace CHECKED placeholders.
"""
from __future__ import annotations

import re
from pathlib import Path

WORKSPACE = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
FILL_NEED = WORKSPACE / "fill_need_nexus.txt"
NEXUS_DB = WORKSPACE / "nexus_id_database.txt"
RESULTS = WORKSPACE / "nexus_fetch_results"
LOAD_TWEAKED = WORKSPACE / "load_order_tweaked.txt"
CHECKED_MARKER = "* (Note: CHECKED – no further info found.)"
PLUG_RE = re.compile(r"^(\d+)\.\s+(.+\.(?:esp|esm|esl))\s*$", re.I)


def load_fill_need() -> dict[str, str]:
    """plugin -> mod name"""
    out = {}
    if not FILL_NEED.exists():
        return out
    for line in FILL_NEED.read_text(encoding="utf-8", errors="replace").strip().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        plug, mod = parts[0].strip(), " ".join(parts[1].split()).strip()
        out[plug] = mod
    return out


def load_nexus_db() -> dict[str, str]:
    """mod name -> nexus id. Uses normalized keys (lowercase) for matching."""
    out = {}
    if not NEXUS_DB.exists():
        return out
    for line in open(NEXUS_DB, encoding="utf-8", errors="replace"):
        m = re.search(r'"(\d+)"\s*,\s*"([^"]+)"', line)
        if m:
            nid, name = m.groups()
            key = " ".join(name.strip().lower().split())
            if key and key not in out:
                out[key] = nid
    return out


def find_nexus_id(mod: str, db: dict[str, str]) -> str | None:
    """Find nexus id for mod name. Exact or normalized match only."""
    key = " ".join(mod.strip().lower().split())
    if key in db:
        return db[key]
    for k, nid in db.items():
        if key == k:
            return nid
    return None


def load_fetch_results() -> dict[str, tuple[str, str]]:
    """nexus_id -> (nexus_mod_name, desc)"""
    out = {}
    if not RESULTS.is_dir():
        return out
    for f in RESULTS.glob("*.txt"):
        if not f.name[:-4].isdigit():
            continue
        nid = f.name[:-4]
        text = f.read_text(encoding="utf-8", errors="replace").strip()
        for line in text.splitlines():
            if "|" in line and not line.startswith("#"):
                parts = line.split("|", 2)
                if len(parts) >= 3:
                    _id, nexus_name, desc = parts[0], parts[1], parts[2]
                    out[nid] = (nexus_name.strip(), desc.strip()[:320])
                break
    return out


def normalize_plug(s: str) -> str:
    return s.strip()


def main():
    fill = load_fill_need()
    db = load_nexus_db()
    fetch = load_fetch_results()

    # plugin -> (nid, nexus_name, desc) where we have fetch data
    plug_to_info: dict[str, tuple[str, str, str]] = {}
    for plug, mod in fill.items():
        nid = find_nexus_id(mod, db)
        if not nid:
            for fid, (fname, _) in fetch.items():
                m, f = mod.strip().lower(), fname.strip().lower()
                if m == f or (len(m) > 12 and len(f) > 12 and (m in f or f in m)):
                    nid = fid
                    break
        if not nid or nid not in fetch:
            continue
        nexus_name, desc = fetch[nid]
        plug_to_info[normalize_plug(plug)] = (nid, nexus_name, desc)

    if not plug_to_info:
        print("No plugin->fetch matches. Ensure nexus_id_database has mod names matching fill_need_nexus.")
        return

    text = LOAD_TWEAKED.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    changes = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = PLUG_RE.match(line)
        if m:
            plug = m.group(2).strip()
            if plug in plug_to_info and i + 1 < len(lines):
                next_line = lines[i + 1]
                if CHECKED_MARKER in next_line or "CHECKED" in next_line.strip():
                    nid, nexus_name, desc = plug_to_info[plug]
                    # Format: .esp name from Nexus NNNNN (Nexus mod name). desc
                    new_note = f"* (Note: {plug} from Nexus {nid} ({nexus_name}). {desc})"
                    if new_note != next_line:
                        lines[i + 1] = new_note
                        changes.append((plug, nid))
        i += 1

    if changes:
        LOAD_TWEAKED.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Updated load_order_tweaked.txt: {len(changes)} CHECKED replaced")
        for plug, nid in changes:
            print(f"  - {plug} <- Nexus {nid}")
        print("\nSync load_order_tweaked_compact and mlox_user_suggested for these mods as needed.")
    else:
        print("No CHECKED entries matched fetch results. Nothing to update.")


if __name__ == "__main__":
    main()
