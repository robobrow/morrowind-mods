#!/usr/bin/env python3
"""Build Kado Lucewind Assets pack from donor city-resource mods.

Copies Meshes / Textures / Icons from (last writer wins on path conflicts):
  1. Izi cities - Balmora
  2. Shabby Balmora Labor Town
  3. Dallara Balmora
  4. Balmora - The City of Contrasts
  5. Balmora - hater8
  6. Brevur of Balmora (official r0/stBrevur* + textures; wins over bundled copies)

OLOB is NOT included: no active LO plugin references OLOB-unique asset paths;
bf/ (Traveling Merchants Luce Edit) comes from Dallara.

Run: python tools/kado_lucewind_assets_pack.py
"""
from __future__ import annotations

import json
import shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")
OUT = MODS / "Kado Lucewind Assets (Izi Shabby hater8 Dallara Contrasts Brevur)"
# Prior pack name (removed on rebuild so MO2 does not keep a stale duplicate)
OUT_LEGACY = MODS / "Kado Lucewind Assets (Izi Shabby hater8 Dallara Contrasts)"

# Copy order: later overwrites earlier on same relative path
DONORS: list[tuple[str, Path]] = [
    ("Izi cities - Balmora", MODS / "Izi cities - Balmora"),
    ("Shabby Balmora Labor Town", MODS / "Shabby Balmora Labor Town"),
    ("Dallara Balmora", MODS / "Dallara Balmora"),
    ("Balmora - The City of Contrasts", MODS / "Balmora - The City of Contrasts"),
    ("Balmora - hater8", MODS / "Balmora - hater8"),
    (
        "Brevur of Balmora - Finally Some Good Statue Mod",
        MODS / "Brevur of Balmora - Finally Some Good Statue Mod",
    ),
]

ASSET_ROOTS = ("Meshes", "Textures", "Icons", "meshes", "textures", "icons")
SKIP_DIR_PARTS = {
    "optional",
    "screenshots",
    "tes3cmdbck",
    "docs",
    "fomod",
    "meta.ini",
}


def should_skip(path: Path, root: Path) -> bool:
    rel_parts = {p.lower() for p in path.relative_to(root).parts}
    return bool(rel_parts & SKIP_DIR_PARTS)


def find_asset_trees(mod_root: Path) -> list[tuple[str, Path]]:
    """Return (canonical_kind, path) for Meshes/Textures/Icons trees."""
    found: list[tuple[str, Path]] = []
    seen: set[Path] = set()
    for dirpath in mod_root.rglob("*"):
        if not dirpath.is_dir():
            continue
        name = dirpath.name
        if name not in ASSET_ROOTS:
            continue
        if should_skip(dirpath, mod_root):
            continue
        # Prefer top-level Meshes/ over Patches/.../Meshes when both exist —
        # still copy all; later donor wins file conflicts across donors.
        kind = name[:1].upper() + name[1:].lower()  # Meshes/Textures/Icons
        if kind == "Meshes" or name.lower() == "meshes":
            kind = "Meshes"
        elif name.lower() == "textures":
            kind = "Textures"
        elif name.lower() == "icons":
            kind = "Icons"
        if dirpath in seen:
            continue
        seen.add(dirpath)
        found.append((kind, dirpath))
    return found


def main() -> int:
    if OUT_LEGACY.exists() and OUT_LEGACY.resolve() != OUT.resolve():
        shutil.rmtree(OUT_LEGACY)
        print(f"Removed legacy pack: {OUT_LEGACY.name}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    # rel_path (Meshes/...) -> (donor_label, src_file)
    winners: dict[str, tuple[str, Path]] = {}
    by_donor: dict[str, int] = defaultdict(int)
    conflicts: list[dict] = []

    for label, root in DONORS:
        if not root.is_dir():
            print(f"MISSING donor: {root}")
            continue
        for kind, tree in find_asset_trees(root):
            for src in tree.rglob("*"):
                if not src.is_file():
                    continue
                if src.suffix.lower() in {".esp", ".esm", ".omwaddon", ".txt", ".md", ".html"}:
                    continue
                if should_skip(src, root):
                    continue
                rel = f"{kind}/{src.relative_to(tree).as_posix()}"
                if rel in winners:
                    old_label, old_src = winners[rel]
                    if old_src.read_bytes() != src.read_bytes():
                        conflicts.append(
                            {
                                "path": rel,
                                "from": old_label,
                                "to": label,
                            }
                        )
                winners[rel] = (label, src)
                by_donor[label] += 1  # counted per pass before overwrite adjust

    # Recount by final winner
    final_by_donor: dict[str, int] = defaultdict(int)
    for label, _src in winners.values():
        final_by_donor[label] += 1

    for rel, (label, src) in sorted(winners.items()):
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

    manifest = {
        "built": datetime.now().isoformat(timespec="seconds"),
        "output": str(OUT),
        "donors_copy_order_last_wins": [d[0] for d in DONORS],
        "file_count": len(winners),
        "files_by_winning_donor": dict(final_by_donor),
        "content_conflicts_overwritten": len(conflicts),
        "conflict_sample": conflicts[:40],
        "olob": "excluded — no LO plugin refs to OLOB-unique paths; bf/ from Dallara",
    }
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (OUT / "README.txt").write_text(
        "\n".join(
            [
                "Kado Lucewind Assets (Izi / Shabby / hater8 / Dallara / Contrasts / Brevur)",
                "",
                "Pluginless mesh/texture/icon pack for Balmora Lucewind (No OLOB).",
                "Lucewind's ESP references custom paths that live in these donor mods;",
                "donor ESPs stay disabled (optional/) — only assets are needed.",
                "",
                "Donors (MO2 folders), merge order last-wins:",
                "  1. Izi cities - Balmora",
                "  2. Shabby Balmora Labor Town",
                "  3. Dallara Balmora  (bf/ for Traveling Merchants Luce Edit)",
                "  4. Balmora - The City of Contrasts",
                "  5. Balmora - hater8",
                "  6. Brevur of Balmora  (r0/stBrevur* statue + textures; official wins)",
                "",
                "OLOB assets are NOT included. Active load order does not reference",
                "OLOB-unique paths; shared prefixes (dkf/dim/izi/bf) come from donors above.",
                "",
                f"Files: {len(winners)}",
                "Regenerate: python tools/kado_lucewind_assets_pack.py",
                "See MANIFEST.json for per-donor counts and conflict list.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (OUT / "meta.ini").write_text(
        "\n".join(
            [
                "[General]",
                "gameName=Morrowind",
                "version=",
                "repository=Nexus",
                "notes=Pluginless Lucewind asset merge: Izi, Shabby, hater8, Dallara, Contrasts, Brevur. Regenerate: python tools/kado_lucewind_assets_pack.py",
                "modid=0",
                "category=-1",
                "nexusFileStatus=1",
                "hasCustomURL=false",
                "converted=false",
                "validated=false",
                "tracked=0",
                "",
            ]
        ),
        encoding="utf-8",
    )

    print(f"Wrote {OUT}")
    print(f"Files: {len(winners)}")
    for k, v in sorted(final_by_donor.items(), key=lambda kv: -kv[1]):
        print(f"  {v:5d}  {k}")
    print(f"Content conflicts overwritten: {len(conflicts)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
