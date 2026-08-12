#!/usr/bin/env python3
"""
Fill CHECKED plugins in load_order_tweaked.txt using readmes (Mods + extracts).
Then output lists for Nexus lookup and user prompt.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

WORKSPACE = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
MODS_DIR = Path(r"C:\Games\Morrowind mods\Mods")
LOAD_TWEAKED = WORKSPACE / "load_order_tweaked.txt"
EXTRACT_JSON = WORKSPACE / "readme_extracts_comprehensive.json"
NEXUS_DB = WORKSPACE / "nexus_id_database.txt"
OUT_NEED_NEXUS = WORKSPACE / "fill_need_nexus.txt"
OUT_NEED_USER = WORKSPACE / "fill_need_user.txt"
CHECKED_MARKER = "* (Note: CHECKED – no further info found.)"
PLUG_RE = re.compile(r"^(\d+)\.\s+(.+\.(?:esp|esm|esl))\s*$", re.I)


def build_plugin_to_mod() -> dict[str, str]:
    """Map plugin filename -> mod folder name."""
    out = {}
    if not MODS_DIR.is_dir():
        return out
    for folder in MODS_DIR.iterdir():
        if not folder.is_dir() or "_separator" in folder.name:
            continue
        for f in folder.rglob("*"):
            if not f.is_file():
                continue
            s = f.suffix.lower()
            if s in (".esp", ".esm", ".esl"):
                name = f.name
                if name not in out:
                    out[name] = folder.name
    return out


def load_extracts() -> dict[str, dict]:
    """Mod name -> {nexus_id, sections, ...}. Also key by folder basename."""
    by_mod = {}
    if not EXTRACT_JSON.exists():
        return by_mod
    for r in json.loads(EXTRACT_JSON.read_text(encoding="utf-8", errors="replace")):
        name = r["mod"]
        by_mod[name] = r
        folder = r.get("folder") or ""
        base = Path(folder).name
        if base and base not in by_mod:
            by_mod[base] = r
    return by_mod


def load_nexus_db() -> dict[str, str]:
    """Mod name -> Nexus ID from nexus_id_database."""
    out = {}
    for line in open(NEXUS_DB, encoding="utf-8", errors="replace"):
        m = re.search(r'"(\d+)"\s*,\s*"([^"]+)"', line)
        if m:
            nid, name = m.groups()
            out[name] = nid
    return out


def brief_note(plug: str, mod: str, ext: dict, nid_db: dict[str, str]) -> str | None:
    """Build a one-line * (Note: ...) or None if no usable info."""
    nid = (ext.get("nexus_id") or nid_db.get(mod)) if ext else nid_db.get(mod)
    sec = (ext.get("sections") or {}) if ext else {}
    req = (sec.get("REQUIREMENTS") or sec.get("REQUIRES") or "").strip()
    con = (sec.get("CONFLICTS") or sec.get("CONFLICT") or "").strip()
    comp = (sec.get("COMPATIBILITY") or "").strip()
    desc = (sec.get("DESCRIPTION") or "").strip()
    # First ~80 chars of description
    desc_brief = (desc[:80] + "…") if len(desc) > 80 else desc
    desc_brief = re.sub(r"\s+", " ", desc_brief).strip()

    parts = []
    if nid:
        parts.append(f"(Nexus: {nid})")
    if desc_brief:
        parts.append(desc_brief)
    if req:
        r = re.sub(r"\s+", " ", req)[:120].strip()
        parts.append(f"Req: {r}")
    if con:
        c = re.sub(r"\s+", " ", con)[:100].strip()
        parts.append(f"Conflict: {c}")
    if comp and not parts:
        c = re.sub(r"\s+", " ", comp)[:80].strip()
        parts.append(c)

    if not parts:
        return None
    text = " ".join(parts).strip()
    return f"* (Note: {text})"


def main():
    plugin_to_mod = build_plugin_to_mod()
    extracts = load_extracts()
    nid_db = load_nexus_db()

    raw = LOAD_TWEAKED.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()
    replacements = []  # (line_idx, new_line)

    need_nexus = []
    need_user = []

    for i, line in enumerate(lines):
        if CHECKED_MARKER not in line and ("CHECKED" not in line or "no further info found" not in line):
            continue
        if i == 0:
            continue
        prev = lines[i - 1].strip()
        m = PLUG_RE.match(prev)
        if not m:
            continue
        _num, plug = m.groups()
        plug = plug.strip()
        mod = plugin_to_mod.get(plug)
        ext = extracts.get(mod) if mod else None
        note = brief_note(plug, mod or "", ext or {}, nid_db)
        if note:
            replacements.append((i, note))
        else:
            if mod and (ext is None or (ext and not ext.get("sections"))):
                need_nexus.append((plug, mod))
            else:
                need_user.append((plug, mod or "(no mod folder)"))

    # Apply replacements
    out_lines = list(lines)
    for idx, new_line in replacements:
        out_lines[idx] = new_line
    LOAD_TWEAKED.write_text("\n".join(out_lines) + "\n", encoding="utf-8")

    with open(OUT_NEED_NEXUS, "w", encoding="utf-8") as f:
        f.write("# Plugins we have a mod for but no readme info. Look up on Nexus.\n")
        for p, m in need_nexus:
            f.write(f"{p}\t{m}\n")
    with open(OUT_NEED_USER, "w", encoding="utf-8") as f:
        f.write("# Plugins we could not match to a mod or have no info. User to paste details.\n")
        for p, m in need_user:
            f.write(f"{p}\t{m}\n")

    print(f"Replaced {len(replacements)} CHECKED notes with readme info.")
    print(f"Need Nexus: {len(need_nexus)} -> {OUT_NEED_NEXUS}")
    print(f"Need user: {len(need_user)} -> {OUT_NEED_USER}")


if __name__ == "__main__":
    main()
