#!/usr/bin/env python3
"""Place straggler Kado ESPs after parents; lock Julan Crystal City last."""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

PROF = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
LIVE = PROF / "loadorder.txt"

# Insert each Kado plugin immediately after its parent (load order = later overrides).
INSERT_AFTER: list[tuple[str, str]] = [
    ("BoV.esm", "Kado BoV Windy Banner Fix.ESP"),
    ("Morrowind Crafting 3.1a.ESP", "Kado MC Galdalior TR ID Fix.ESP"),
    ("FloraAndFauna.ESP", "Kado Flora Fauna Anim Fix.ESP"),
    ("CalderaGovernorsManor.ESP", "Kado Caldera Helvi Chest Fix.ESP"),
    (
        "OAAB Brother Junipers Twin Lamps - Camonna Tong Compatibility Patch.esp",
        "Kado CS FairKey Stub.ESP",
    ),
    ("FTG_Pants_VanillaBodyFix.esp", "Kado FTG Pants Agt Crash Fix.ESP"),
    ("GildergreenOfBalmora.esp", "Kado Gildergreen Lucewind Pathgrid Fix.ESP"),
    ("Atmospheric Delights.ESP", "Kado Desele Wall Fix.ESP"),
    ("Magical Mainland Homes v3.1.ESP", "Kado MMH Narsis Chest Wares Fix.ESP"),
]

KADO_SET = {k for _, k in INSERT_AFTER}
LAST = "Julan in the Crystal City.ESP"


def load_lo(path: Path) -> list[str]:
    lines = [
        ln.strip()
        for ln in path.read_text(encoding="utf-8", errors="replace").splitlines()
        if ln.strip() and not ln.startswith("#")
    ]
    return lines


def write_mo2(path: Path, plugins: list[str]) -> None:
    # CRLF, no BOM, trailing newline
    text = "\r\n".join(plugins) + "\r\n"
    path.write_bytes(text.encode("utf-8"))


def main() -> int:
    plugins = load_lo(LIVE)
    stamp = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
    src_bak = PROF / f"loadorder.txt.{stamp}_pre_kado"
    shutil.copy2(LIVE, src_bak)

    # Drop moon sugar plugins if present
    drop_substr = ("moon sugar",)
    before = len(plugins)
    plugins = [p for p in plugins if not any(s in p.lower() for s in drop_substr)]
    if len(plugins) != before:
        print(f"Removed {before - len(plugins)} Moon Sugar plugin(s)")

    # Pull Kados out of current order
    found = [p for p in plugins if p in KADO_SET]
    missing = sorted(KADO_SET - set(found))
    if missing:
        print("WARN missing from LO (will still insert):", missing)
    plugins = [p for p in plugins if p not in KADO_SET]

    # Insert after parents (parent must exist)
    for parent, kado in INSERT_AFTER:
        if parent not in plugins:
            raise SystemExit(f"Parent not in loadorder: {parent} (for {kado})")
        idx = plugins.index(parent)
        plugins.insert(idx + 1, kado)
        print(f"  after {parent!r} -> {kado}")

    # Crystal City last
    if LAST not in plugins:
        raise SystemExit(f"Missing {LAST}")
    plugins = [p for p in plugins if p != LAST]
    plugins.append(LAST)

    out = PROF / f"loadorder.txt.{stamp}"
    write_mo2(out, plugins)
    print(f"\nWrote {out.name} ({len(plugins)} plugins)")
    print(f"Pre-backup: {src_bak.name}")

    # Quick verify placements
    idx = {p: i for i, p in enumerate(plugins)}
    print("\nVerify:")
    for parent, kado in INSERT_AFTER:
        ok = idx[parent] < idx[kado]
        print(f"  {'OK' if ok else 'BAD'} {parent} ({idx[parent]+1}) < {kado} ({idx[kado]+1})")
    print(f"  Last: {plugins[-1]} {'OK' if plugins[-1]==LAST else 'BAD'}")
    print(f"\nAPPLY:\n  python tools/apply_profile_loadorder.py --source {out.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
