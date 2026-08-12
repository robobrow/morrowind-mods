#!/usr/bin/env python3
"""
Fetch 60 Nexus mod pages, one at a time. 60s between 1–30, 120s between 31–60.
Save each response to nexus_fetch_results/{id}.txt. Stop on any fetch error.
"""
from __future__ import annotations

import re
import time
import urllib.request
from pathlib import Path

WORKSPACE = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
BATCH = WORKSPACE / "nexus_fetch_batch_60.txt"
OUT_DIR = WORKSPACE / "nexus_fetch_results"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

def main():
    OUT_DIR.mkdir(exist_ok=True)
    lines = []
    for line in BATCH.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t", 1)
        if len(parts) >= 1 and parts[0].isdigit():
            nid = parts[0].strip()
            name = parts[1].strip() if len(parts) > 1 else ""
            lines.append((nid, name))

    total = len(lines)
    print(f"Fetching {total} mods. 60s delay for 1–30, 120s for 31–{total}.")

    for i, (nid, name) in enumerate(lines):
        url = f"https://www.nexusmods.com/morrowind/mods/{nid}"
        out = OUT_DIR / f"{nid}.txt"
        delay = 60 if i < 30 else 120

        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=45) as r:
                body = r.read().decode("utf-8", errors="replace")
            out.write_text(f"# {name}\n# {url}\n\n{body}", encoding="utf-8")
            print(f"  [{i+1}/{total}] {nid} {name[:50]} OK")
        except Exception as e:
            print(f"  [{i+1}/{total}] {nid} FAIL: {e}")
            raise SystemExit(1)

        if i < total - 1:
            time.sleep(delay)

    print("Done.")

if __name__ == "__main__":
    main()
