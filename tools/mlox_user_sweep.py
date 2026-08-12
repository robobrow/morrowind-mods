#!/usr/bin/env python3
"""Sweep live loadorder against mlox_user_suggested ORDER lines."""
from __future__ import annotations

import re
from pathlib import Path

LO = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt")
USER = Path(r"c:\Games\Steam\steamapps\common\Morrowind\mlox_user_suggested.txt")
OUT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\MLOX_USER_SWEEP_2026_07_03.txt")


def load_plugins(path: Path) -> list[str]:
    return [
        l.strip()
        for l in path.read_text(encoding="utf-8", errors="replace").splitlines()
        if l.strip() and not l.startswith("#")
    ]


def resolve(name: str, idx: dict[str, int]) -> str | None:
    n = name.strip().strip('"').lower()
    n = n.replace(" (luceLW)", "").replace("whitesuran 2 - md edition.esp", "whitesuran2_md_edition.esp")
    if n in idx:
        return n
    for k in idx:
        if k == n:
            return k
    # partial: first token match for long names
    base = n.replace(".esp", "").replace(".esm", "")
    hits = [k for k in idx if base in k or k.replace(".esp", "") in base]
    if len(hits) == 1:
        return hits[0]
    return None


def main() -> None:
    plugins = load_plugins(LO)
    idx = {p.lower(): i for i, p in enumerate(plugins)}

    pairs: list[tuple[str, str, str]] = []
    for line in USER.read_text(encoding="utf-8", errors="replace").splitlines():
        for m in re.finditer(
            r'ORDER:\s*"([^"]+)"\s+"([^"]+)"',
            line,
            re.I,
        ):
            pairs.append((m.group(1), m.group(2), line.strip()[:140]))
        for m in re.finditer(
            r'ORDER:\s*"([^"]+)"\s+BEFORE\s+"([^"]+)"',
            line,
            re.I,
        ):
            pairs.append((m.group(1), m.group(2), line.strip()[:140]))

    seen: set[tuple[str, str]] = set()
    violations: list[str] = []
    satisfied: list[str] = []
    missing: list[str] = []

    for a, b, ctx in pairs:
        key = (a.lower(), b.lower())
        if key in seen:
            continue
        seen.add(key)
        pa, pb = resolve(a, idx), resolve(b, idx)
        if not pa or not pb:
            if pa or pb:
                missing.append(f"  partial: {a} -> {b} | {ctx}")
            continue
        if idx[pa] < idx[pb]:
            satisfied.append(f"  OK #{idx[pa]+1} {plugins[idx[pa]]} before #{idx[pb]+1} {plugins[idx[pb]]}")
        else:
            violations.append(
                f"  FAIL #{idx[pa]+1} {plugins[idx[pa]]} should be before "
                f"#{idx[pb]+1} {plugins[idx[pb]]}\n       {ctx}"
            )

    lines = [
        "MLOX user-suggested ORDER sweep",
        f"Source: {LO.name} ({len(plugins)} plugins)",
        "",
        f"Unique ORDER pairs checked (both installed): {len(satisfied) + len(violations)}",
        f"Violations: {len(violations)}",
        f"Satisfied: {len(satisfied)}",
        "",
    ]
    if violations:
        lines.append("VIOLATIONS:")
        lines.extend(violations)
        lines.append("")
    else:
        lines.append("No mlox_user_suggested ORDER violations (installed pairs only).")
        lines.append("")

    lines.append("Sample satisfied (first 15):")
    lines.extend(satisfied[:15])

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(OUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
