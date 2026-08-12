#!/usr/bin/env python3
"""Fix Seyda Neen BodyPart CTD — BB ZW vs Better Clothes / Better Robes.

MWSE.log (2026-07-05 22:39): EXCEPTION in BodyPart::setupHumanoidNodes
Stack: poisonguard robe (Better Robes.ESP) + BC_common_pants warnings.

Better Bodies ZW uses unified bb_skinm_* meshes; Better Clothes pants need split
Ma/Mk/Ml bodyparts — incompatible. Disable BC + Better Robes until BB stack is fixed.

Also disables PlayableChildrenRaceCheck.esp (extra child bodypart layer).
"""
from __future__ import annotations

import shutil
import sys
from datetime import datetime
from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
LOADORDER = PROFILE / "loadorder.txt"
MODLIST = PROFILE / "modlist.txt"
INI = PROFILE / "Morrowind.ini"
STAMP = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")

DISABLE_PLUGINS = {
    "Better Bodies.esp",  # from ZW (unified bb_skin); incompatible with BC; no 3.0 esp in install
    "Better Clothes Complete.ESP",
    "Better Clothes Complete - Bodypart Race Fix.ESP",
    "Better Robes.ESP",
    "Better Robes TR.esp",
    "PlayableChildrenRaceCheck.esp",
}

# ZW esp forces bb\\ unified skins; keep 3.0 split meshes for a future proper BB esp install.
DISABLE_MODS = {
    "Better Bodies ZW",
}


def backup(path: Path) -> None:
    dest = path.with_suffix(path.suffix + f".{STAMP}_before_bodypart_fix")
    shutil.copy2(path, dest)
    print(f"backup: {dest.name}")


def fix_loadorder() -> list[str]:
    lines = LOADORDER.read_text(encoding="utf-8", errors="replace").splitlines()
    kept: list[str] = []
    removed: list[str] = []
    for line in lines:
        name = line.strip()
        if not name or name.startswith("#"):
            kept.append(line)
            continue
        if name in DISABLE_PLUGINS:
            removed.append(name)
            continue
        kept.append(line)
    if removed:
        print("loadorder: disabled", ", ".join(removed))
    else:
        print("loadorder: nothing to remove (already disabled?)")
    LOADORDER.write_text("\n".join(kept) + "\n", encoding="utf-8")
    return [l.strip() for l in kept if l.strip() and not l.strip().startswith("#")]


def fix_modlist() -> None:
    lines = MODLIST.read_text(encoding="utf-8", errors="replace").splitlines()
    out: list[str] = []
    n = 0
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("+") or stripped.startswith("-"):
            name = stripped[1:].strip()
            if name in DISABLE_MODS and stripped.startswith("+"):
                out.append("-" + name)
                n += 1
                continue
        out.append(line)
    MODLIST.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"modlist: disabled {n} mod(s): {', '.join(DISABLE_MODS)}")


def sync_ini(plugins: list[str]) -> None:
    text = INI.read_text(encoding="utf-8", errors="replace")
    header = "[Game Files]"
    if header not in text:
        raise SystemExit("Morrowind.ini missing [Game Files]")
    before, _, after = text.partition(header)
    after_lines = after.splitlines(keepends=True)
    end = 0
    while end < len(after_lines):
        s = after_lines[end].strip()
        if s.startswith("[") and s.endswith("]"):
            break
        if s.startswith("GameFile") or s == "":
            end += 1
            continue
        break
    game_section = "".join(f"GameFile{i}={name}\n" for i, name in enumerate(plugins))
    INI.write_text(before + header + "\n" + game_section + "".join(after_lines[end:]), encoding="utf-8")
    print(f"Morrowind.ini: synced {len(plugins)} GameFile entries")


def main() -> int:
    for path in (LOADORDER, MODLIST, INI):
        if not path.exists():
            print(f"Missing: {path}", file=sys.stderr)
            return 1
        backup(path)

    plugins = fix_loadorder()
    fix_modlist()
    sync_ini(plugins)
    print("Done. End Task MO2, reopen, test Seyda Neen.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
