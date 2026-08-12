#!/usr/bin/env python3
"""Audit MEC, Twin Lamps, Sixth House, Morag Tong, and standalone quest mods."""
from __future__ import annotations

from pathlib import Path

POINTER = Path(
    r"c:\Games\Steam\steamapps\common\Morrowind\bs files\LOADORDER_LATEST_BACKUP.txt"
)
LOADORDER = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado"
) / POINTER.read_text(encoding="utf-8").splitlines()[0].strip()

RULES: list[tuple[str, str, str, str]] = [
    # Morag Tong / MEC (tong_analysis, nexus_id_database, load_order_tweaked_compact)
    ("Stav_WebofMephala.ESP", "Morag Tong Redux.esp", "hard", "WoM before Morag Tong Redux"),
    ("Stav_WebofMephala.ESP", "Morrowind Extended Cut.esp", "hard", "WoM before MEC"),
    ("Morag Tong Redux.esp", "Morrowind Extended Cut.esp", "hard", "Morag Tong Redux before MEC"),
    # MEC chain (mec_compatibility_analysis)
    ("Morrowind Extended Cut.esp", "MEC - TR Patch.esp", "hard", "MEC base before TR patch"),
    ("MEC - TR Patch.esp", "MEC - MA Patch.esp", "hard", "MEC patch chain"),
    ("MEC - MA Patch.esp", "MEC - MGToP Patch.esp", "hard", "MEC patch chain"),
    ("MEC - MGToP Patch.esp", "MEC - LGNPC Patch.esp", "hard", "MEC patch chain"),
    ("MEC - LGNPC Patch.esp", "OAAB Twin Lamps - MW Extended Cut patch.ESP", "hard", "LGNPC patch before TL-MEC patch"),
    ("OAAB Twin Lamps - MW Extended Cut patch.ESP", "Fate of Morrowind.esp", "hard", "TL-MEC patch before Fate"),
    ("Morrowind Extended Cut.esp", "Fate of Morrowind.esp", "hard", "MEC before Fate epilogue"),
    # Twin Lamps (BJTL readme v2.5, twin_lamps_mods_analysis)
    ("LDM - Context Matters 1.7.ESP", "OAAB Brother Junipers Twin Lamps.esp", "hard", "LDM before BJTL"),
    ("OAAB Brother Junipers Twin Lamps.esp", "OAAB Twin Lamps - MW Extended Cut patch.ESP", "hard", "BJTL before TL-MEC patch"),
    ("Morrowind Extended Cut.esp", "OAAB Twin Lamps - MW Extended Cut patch.ESP", "hard", "MEC before TL-MEC patch"),
    ("OAAB Brother Junipers Twin Lamps.esp", "OAAB Brother Junipers Twin Lamps - Script Fix.esp", "hard", "BJTL before script fix"),
    (
        "OAAB Brother Junipers Twin Lamps.esp",
        "OAAB Brother Junipers Twin Lamps - Camonna Tong Compatibility Patch.esp",
        "hard",
        "BJTL before Camonna Tong patch",
    ),
    (
        "Camonna Tong Boat Service.ESP",
        "OAAB Brother Junipers Twin Lamps - Camonna Tong Compatibility Patch.esp",
        "hard",
        "Camonna boat before BJTL Camonna patch",
    ),
    ("Patch for Purists.esm", "OAAB Brother Junipers Twin Lamps.esp", "hard", "PfP esm before BJTL"),
    # Sixth House block (mlox_user_suggested line 674)
    ("Beware the Sixth House.ESP", "solSixthHouseAmulet.esp", "hard", "Sixth House block order"),
    ("solSixthHouseAmulet.esp", "Sixth House Pirates.ESP", "hard", "Sixth House block order"),
    ("Sixth House Pirates.ESP", "Sixth House Smugglers.ESP", "hard", "Sixth House block order"),
    ("Sixth House Smugglers.ESP", "Joinable Sixth House - So to Speak.ESP", "hard", "Sixth House block order"),
    ("Joinable Sixth House - So to Speak.ESP", "Mamaea Awakened.ESP", "soft", "Joinable before Mamaea (ecosystem)"),
    ("Lucid Disturbing Dreams.ESP", "Joinable Sixth House - So to Speak.ESP", "soft", "Lucid before Joinable (analyze_esp_order)"),
    ("Morrowind Extended Cut.esp", "Lucid Disturbing Dreams.ESP", "soft", "MEC before Lucid (quest framework)"),
    # Memento / Julan
    ("Memento Mori.ESP", "Julan and Memento Mori patch.esp", "hard", "Memento before Julan patch"),
    # Quest mods internal (mlox_user_suggested ORDER line 658) — partial chain where installed
    ("Sotha Sil Treasure Hunt.ESP", "Sotha Sil Treasure Hunt 2.ESP", "soft", "SSH1 before SSH2"),
    ("The Scholar of Dagon Fel.ESP", "Clean_Dagon Fel - Mages Adventures.ESP", "soft", "Dagon Fel quest pair"),
    ("Pilgrims in Peril.esp", "Pilgrimage of Storm and War.esp", "soft", "pilgrimage quests"),
    # ROHT / Twin Lamps narrative (twin_lamps readme warning)
    ("OAAB Brother Junipers Twin Lamps.esp", "ROHT_2_0_8.ESP", "info", "complete BJTL before ROHT Duke Dren death (readme)"),
]

CONFLICTS: list[tuple[str, str, str]] = [
    (
        "OAABBrotherJunipersTwinLamps_MarbledZafirbelBay_patch.esp",
        "orphan",
        "master testing doc: disable orphan MarbledZafirbel Twin Lamps patch (use Camonna Tong compat patch instead)",
    ),
    (
        "Nevena's Twin Lamps",
        "not_installed",
        "BJTL readme: NOT compatible with Nevena's Twin Lamps (not in loadorder — OK)",
    ),
]

WARN_PLUGINS: list[tuple[str, str]] = [
    ("Concept art palace.esp", "orphan Vivec patch — no base in modlist"),
    ("Tribunal Temple Redux.ESP", "MEC lists Temple Expanded compat; Redux likely OK but verify in-game"),
    ("R3 - Optional - Morag Tong Polished.esp", "MEC bundles MTP; standalone optional may overlap — user keeps per testing doc"),
]


def main() -> None:
    plugins = [
        l.strip()
        for l in LOADORDER.read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.startswith("#")
    ]
    idx = {p: i for i, p in enumerate(plugins)}
    fails: list[str] = []
    soft: list[str] = []
    oks: list[str] = []

    def resolve(pat: str) -> str | None:
        pat_l = pat.lower()
        for p in plugins:
            if p.lower() == pat_l:
                return p
        hits = [p for p in plugins if pat_l in p.lower()]
        return hits[0] if len(hits) == 1 else None

    print("=== QUEST / MEC / TWIN LAMPS AUDIT ===\n")
    for before, after, severity, label in RULES:
        a, b = resolve(before), resolve(after)
        if not a or not b:
            print(f"SKIP ({label}): missing {before if not a else after}")
            continue
        bi, ai = idx[a], idx[b]
        line = f"{severity.upper()} ({label}): {a} #{bi+1} {'<' if bi < ai else '>'} {b} #{ai+1}"
        if bi < ai:
            oks.append(line)
            print(f"OK {line}")
        elif severity == "info":
            print(f"NOTE {line}")
        elif severity == "soft":
            soft.append(line)
            print(f"WARN {line}")
        else:
            fails.append(line)
            print(f"FAIL {line}")

    print("\n--- CONFLICT / ORPHAN FLAGS ---")
    for pat, kind, msg in CONFLICTS:
        if kind == "not_installed":
            print(f"OK ({msg})")
            continue
        hit = resolve(pat) if pat != "Nevena's Twin Lamps" else None
        if hit:
            print(f"WARN #{idx[hit]+1} {hit}: {msg}")
        else:
            print(f"OK (not in loadorder): {pat}")

    for pat, msg in WARN_PLUGINS:
        hit = resolve(pat)
        if hit:
            print(f"NOTE #{idx[hit]+1} {hit}: {msg}")

    keys = [
        "Stav_WebofMephala.ESP",
        "Morag Tong Redux.esp",
        "Morrowind Extended Cut.esp",
        "MEC - LGNPC Patch.esp",
        "OAAB Twin Lamps - MW Extended Cut patch.ESP",
        "Fate of Morrowind.esp",
        "LDM - Context Matters 1.7.ESP",
        "OAAB Brother Junipers Twin Lamps.esp",
        "Beware the Sixth House.ESP",
        "Joinable Sixth House - So to Speak.ESP",
        "Mamaea Awakened.ESP",
        "Lucid Disturbing Dreams.ESP",
        "TheGardenOfDreams.esp",
        "Memento Mori.ESP",
        "OAABBrotherJunipersTwinLamps_MarbledZafirbelBay_patch.esp",
    ]
    print("\n--- KEY POSITIONS ---")
    for k in keys:
        if k in idx:
            print(f"  #{idx[k]+1:3d} {k}")

    print(f"\nSUMMARY: {len(oks)} OK, {len(fails)} FAIL, {len(soft)} SOFT WARN")


if __name__ == "__main__":
    main()
