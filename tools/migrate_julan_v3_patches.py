#!/usr/bin/env python3
"""Move vanilla-v3 Julan patch ESPs from BCOM Patches mod into v3.0 Patches mod."""
from __future__ import annotations

import shutil
from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")
BCOM = MODS / "Julan Ashlander Companion BCOM Patches"
V3 = MODS / "Julan Ashlander Companion v3.0 Patches"

# v3.0 vanilla Julan — move these active/shared patches out of BCOM pack.
MOVE_ROOT = [
    "Julan and Ashfall patch.esp",
    "Julan and Astrologians Guild.esp",
    "Julan and Balmora Gravemarket.ESP",
    "Julan and DoO patch.ESP",
    "Julan and Ebonheart Underworks patch.esp",
    "Julan and Memento Mori patch.esp",
    "Julan and MMH patch.esp",
    "Julan and OAAB_Data patch.esp",
    "Julan and OBJTL patch.esp",
    "Julan and SME patch.esp",
    "Julan in Tel Eurus.esp",
    "Julan in the Crystal City.esp",
]

# optional folder extras used with vanilla v3 (enable on right if you use those mods)
MOVE_OPTIONAL = [
    "Julan and DEG Redaynia patch.esp",
    "Julan and VWE patch.ESP",
]

# stay in BCOM pack (BCOM-only); do not move
BCOM_ONLY = {
    "Julan and BCOM patch.esp",
    "Julan and SSE patch.esp",
    "Julan and Tel Morgana patch.esp",
    "Julan and Undercity patch.esp",
    "Julan and TR patch.esp",  # use Julan Ashlander Companion TR Patch mod instead
}


def move_file(src: Path, dst: Path) -> bool:
    if not src.is_file():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    shutil.move(str(src), str(dst))
    print(f"  moved {src.name}")
    return True


def readme_for(esp_name: str) -> list[Path]:
    stem = Path(esp_name).stem
    hits = []
    for p in BCOM.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() not in {".txt", ".md"}:
            continue
        if stem.lower() in p.stem.lower() and "readme" in p.name.lower():
            hits.append(p)
    return hits


def main() -> None:
    if not BCOM.is_dir():
        raise SystemExit(f"Missing BCOM mod folder: {BCOM}")

    V3.mkdir(exist_ok=True)
    (V3 / "optional").mkdir(exist_ok=True)

    meta = BCOM / "meta.ini"
    if meta.is_file() and not (V3 / "meta.ini").is_file():
        shutil.copy2(meta, V3 / "meta.ini")

    moved = 0
    for name in MOVE_ROOT:
        if move_file(BCOM / name, V3 / name):
            moved += 1
            for rm in readme_for(name):
                move_file(rm, V3 / rm.name)

    for name in MOVE_OPTIONAL:
        if move_file(BCOM / "optional" / name, V3 / "optional" / name):
            moved += 1
            for rm in readme_for(name):
                move_file(rm, V3 / "optional" / rm.name)

    note = V3 / "KADO_INSTALL.txt"
    note.write_text(
        """Julan v3.0 Patches — Kado setup (migrated from BCOM pack folder)
================================================================

Base mod (separate MO2 mod):
  KS_Julan_Ashlander_Companion_3.0_beta
  Plugin: KS_Julan_Ashlander Companion_3.0_beta.esp  (must load BEFORE all Julan patches)

TR patch (separate MO2 mod — newer than v3 pack):
  Julan Ashlander Companion TR Patch
  Plugin: Julan and TR patch.esp  (load after other Julan patches)

Enable on right panel (v3.0 vanilla):
  KS_Julan_Ashlander Companion_3.0_beta.esp
  Julan and Ashfall patch.esp
  Julan and Astrologians Guild.esp
  Julan and Balmora Gravemarket.ESP
  Julan and DoO patch.ESP
  Julan and Ebonheart Underworks patch.esp
  Julan and Memento Mori patch.esp
  Julan and MMH patch.esp
  Julan and OAAB_Data patch.esp
  Julan and OBJTL patch.esp
  Julan and SME patch.esp
  Julan in Tel Eurus.esp
  Julan in the Crystal City.esp
  Julan and TR patch.esp
  optional/Julan and DEG Redaynia patch.esp   (if using that location mod)
  optional/Julan and VWE patch.ESP            (if using Vanilla Weapon Expansion)

Do NOT enable (BCOM-only — left in BCOM Patches mod, mod disabled):
  Julan and BCOM patch.esp
  Julan and SSE patch.esp
  Julan and Tel Morgana patch.esp
  Julan and Undercity patch.esp

IMPORTANT — reinstall v1.7.0.0 from Nexus 55367:
  MO2: Nexus -> Julan Ashlander Companion Patches (55367)
       -> Optional: "Julan Ashlander Companion v3.0 Patches" v1.7.0.0
       -> Install to THIS mod folder (replace ESPs).
  ESPs moved here from the BCOM pack are the wrong build for vanilla v3 dialogue.
""",
        encoding="utf-8",
    )

    print(f"Moved {moved} ESP(s) into {V3}")
    print("BCOM-only ESPs left in BCOM folder:", ", ".join(sorted(BCOM_ONLY)))


if __name__ == "__main__":
    main()
