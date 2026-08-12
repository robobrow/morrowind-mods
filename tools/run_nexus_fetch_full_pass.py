#!/usr/bin/env python3
"""
Nexus fetch: ONE MOD AT A TIME. 220-330s wait BEFORE every request (except the first).
Never hit Nexus without waiting. After each successful fetch: save, update live docs, sleep, next.
On failure: sleep before next attempt. Extract description + files contained (up to optional) when possible.
"""
import random
import re
import time
from pathlib import Path
try:
    from urllib.request import urlopen, Request
    from urllib.error import URLError
except ImportError:
    urlopen = Request = URLError = None

WORKSPACE = Path(r"c:\Games\Steam\steamapps\common\Morrowind")
RESULTS = WORKSPACE / "nexus_fetch_results"
NEXUS_DB = WORKSPACE / "nexus_id_database.txt"

# Main pass: remaining mods with known IDs. Web-search exact mod name to find Nexus link when ID unknown.
# After run: python fill_live_docs_from_nexus_fetch.py
MAIN_PASS = [
    (48610, "Improved Inns Expanded"),
    (57823, "Drunk in Morrowind"),
    (54401, "Vvardenfell Ablutions"),
    (49359, "The Secret Trading Hub"),
    (53627, "Markgran Forest"),
    (54106, "Bountiful Blue Kanet"),
    (47933, "Rather Nice Factor's Estate"),
    (50957, "Telvanni Sea Beacons"),
    (48422, "Various Patches for TOTSP"),
    (50272, "Caius Rooftop Renovations"),
]

# Skipped from previous batches - retry at end if still need Nexus fetch (43237 Stav's Boxes removed)
# FILLED (user-provided; nexus_fetch_results/*.txt exist): 53352, 56621, 56661, 47472, 51974, 54081, 51443, 42924, 53907, 57663, 55252, 51687, 53238, 56803, 53332, 52116, 47894, 53825
SKIP_RETRY = []

def fetch_mod(id_: int, name: str) -> str | None:
    url = f"https://www.nexusmods.com/morrowind/mods/{id_}"
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; CursorBot/1.0)"})
    try:
        with urlopen(req, timeout=60) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception as e:
        print(f"  TIMEOUT/ERROR {id_}: {e}")
        return None

def extract_desc(html: str) -> str:
    m = re.search(r'<meta name="description" content="([^"]+)"', html, re.DOTALL)
    if m:
        return m.group(1).strip()[:200]
    m = re.search(r"About this mod\s*</[^>]+>\s*([^<]+)", html, re.DOTALL)
    if m:
        return m.group(1).strip()[:200]
    return ""

def extract_files(html: str) -> str:
    """Best-effort: extract .esp/.esm filenames from page (main + optional)."""
    # Look for file links / names in common Nexus patterns
    found = set()
    for m in re.finditer(r'([A-Za-z0-9_\s\-]+\.(?:esp|esm|esl))', html):
        name = m.group(1).strip()
        if len(name) < 4 or len(name) > 80:
            continue
        if name.lower().endswith(('.esp', '.esm', '.esl')):
            found.add(name)
    if not found:
        return ""
    return " | Files: " + ", ".join(sorted(found)[:15])

def do_sleep():
    s = random.randint(220, 330)
    print(f"  Sleeping {s}s before next Nexus request...")
    time.sleep(s)

def run_pass(ids: list[tuple[int, str]], label: str) -> list[tuple[int, str]]:
    skipped = []
    last_hit_nexus = False  # True if we just made a request (success or fail)
    for i, (id_, name) in enumerate(ids):
        if (RESULTS / f"{id_}.txt").exists():
            print(f"[{label}] Skip {id_} {name} (already fetched)")
            continue
        if last_hit_nexus:
            do_sleep()
        print(f"[{label}] Fetching {id_} {name} ({i+1}/{len(ids)})...")
        html = fetch_mod(id_, name)
        last_hit_nexus = True
        if html is None:
            skipped.append((id_, name))
            continue
        desc = extract_desc(html)
        files_note = extract_files(html)
        if files_note:
            desc = (desc + files_note)[:300]
        line = f"{id_}|{name}|{desc}\n"
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / f"{id_}.txt").write_text(f"# {name}\n{line}", encoding="utf-8")
        print(f"  OK: {desc[:100]}...")
        # Update live docs for this one mod
        import subprocess
        r = subprocess.run(
            ["python", str(WORKSPACE / "fill_live_docs_from_nexus_fetch.py")],
            cwd=str(WORKSPACE), capture_output=True, text=True, timeout=30
        )
        if r.returncode == 0 and "Updated" in r.stdout:
            print("  Live docs updated.")
    return skipped

def main():
    print("=== MAIN PASS (one mod at a time, 220-330s between each Nexus hit) ===")
    skipped_main = run_pass(MAIN_PASS, "MAIN")
    print("\n=== SKIP RETRY PASS (until first fail) ===")
    all_skip = skipped_main + SKIP_RETRY
    last_hit_nexus = True  # always sleep before first retry to be safe
    for id_, name in all_skip:
        if (RESULTS / f"{id_}.txt").exists():
            continue
        if last_hit_nexus:
            do_sleep()
        print(f"Retry {id_} {name}...")
        html = fetch_mod(id_, name)
        last_hit_nexus = True
        if html is None:
            print("  *** FAILED AGAIN - Please paste mod description for:", name, f"(Nexus ID: {id_}) ***")
            print("  Stopping retry pass. Add your paste to nexus_fetch_results/manual/ or update live docs directly.")
            break
        desc = extract_desc(html)
        files_note = extract_files(html)
        if files_note:
            desc = (desc + files_note)[:300]
        line = f"{id_}|{name}|{desc}\n"
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / f"{id_}.txt").write_text(f"# {name}\n{line}", encoding="utf-8")
        print("  OK")
        import subprocess
        r = subprocess.run(
            ["python", str(WORKSPACE / "fill_live_docs_from_nexus_fetch.py")],
            cwd=str(WORKSPACE), capture_output=True, text=True, timeout=30
        )
        if r.returncode == 0 and "Updated" in r.stdout:
            print("  Live docs updated.")
    print("\nDone.")

if __name__ == "__main__":
    main()
