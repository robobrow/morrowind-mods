"""Audit MO2 load order: group related ESPs and check mlox ORDER rules."""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

LOADORDER = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
)
MLOX_BASE = Path(r"C:\Games\Steam\steamapps\common\Morrowind\mlox_base.txt")
MLOX_USER = Path(r"C:\Games\Morrowind mods\mlox_user.txt")
OUT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\LOADORDER_GROUP_AUDIT.txt")


def load_plugins(path: Path) -> list[str]:
    plugins = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            plugins.append(line)
    return plugins


def plugin_index(plugins: list[str]) -> dict[str, int]:
    return {p.lower(): i + 1 for i, p in enumerate(plugins)}


def normalize_name(s: str) -> str:
    return s.strip().strip('"').strip("'")


def parse_mlox_orders(text: str) -> list[tuple[str, str, str]]:
    """Return (before, after, source_line) from [Order] blocks."""
    orders: list[tuple[str, str, str]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if re.match(r"^\s*\[Order\]\s*$", lines[i], re.I):
            block: list[str] = []
            i += 1
            while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith("["):
                block.append(lines[i].strip())
                i += 1
            # consecutive pairs in block
            for j in range(len(block) - 1):
                a, b = normalize_name(block[j]), normalize_name(block[j + 1])
                if a and b:
                    orders.append((a, b, block[j] + " -> " + block[j + 1]))
            continue
        # inline ORDER "A" "B" style (mlox_user_suggested)
        m = re.match(r'^\s*ORDER\s+"([^"]+)"\s+"([^"]+)"', lines[i], re.I)
        if m:
            orders.append((m.group(1), m.group(2), lines[i].strip()))
        i += 1
    return orders


def find_plugin(pattern: str, idx: dict[str, int], plugins: list[str]) -> tuple[str | None, int | None]:
    pat = pattern.lower()
    if pat in idx:
        for p in plugins:
            if p.lower() == pat:
                return p, idx[pat]
    # suffix match
    for p in plugins:
        pl = p.lower()
        if pl == pat or pl.endswith("/" + pat):
            return p, idx[pl]
        base = Path(p).stem.lower()
        if base == pat.replace(".esp", "").replace(".esm", ""):
            return p, idx[pl]
    # contains
    for p in plugins:
        if pat in p.lower():
            return p, idx[p.lower()]
    return None, None


def group_key(name: str) -> str:
    """Derive mod-family prefix for grouping."""
    stem = Path(name).stem
    # strip common suffixes
    for sep in [" - ", " -- ", "_patch", " patch", " Patch"]:
        if sep in stem:
            stem = stem.split(sep)[0]
    # take first 2-3 tokens
    parts = re.split(r"[\s_\-]+", stem)
    if not parts:
        return stem[:20]
    if parts[0].upper() in ("OAAB", "LGNPC", "BCOM", "TR", "TOTSP", "GITD", "VFWE", "R3", "ROHT"):
        if len(parts) > 1:
            return (parts[0] + " " + parts[1]).upper()[:24]
        return parts[0].upper()
    if parts[0].lower() in ("vurt", "vurt's", "better", "merged", "nine-holes", "nine", "holidays"):
        return " ".join(parts[:3])[:28]
    if len(parts) >= 2 and parts[1].lower() in ("across", "holes", "bodies", "clothes", "robes"):
        return " ".join(parts[:3])[:28]
    return parts[0][:24]


def main() -> None:
    plugins = load_plugins(LOADORDER)
    idx = plugin_index(plugins)
    idx_set = set(idx.keys())

    base_text = MLOX_BASE.read_text(encoding="utf-8", errors="replace")
    user_text = MLOX_USER.read_text(encoding="utf-8", errors="replace")
    all_orders = parse_mlox_orders(base_text) + parse_mlox_orders(user_text)

    violations: list[str] = []
    satisfied: list[str] = []
    skipped_missing: list[str] = []

    seen_pairs: set[tuple[str, str]] = set()
    for before_pat, after_pat, ctx in all_orders:
        key = (before_pat.lower(), after_pat.lower())
        if key in seen_pairs:
            continue
        seen_pairs.add(key)

        a_name, a_pos = find_plugin(before_pat, idx, plugins)
        b_name, b_pos = find_plugin(after_pat, idx, plugins)
        if a_name is None or b_name is None:
            if a_name or b_name:
                skipped_missing.append(f"partial: {before_pat} / {after_pat}")
            continue
        if a_pos > b_pos:
            violations.append(
                f"ORDER VIOLATION: '{a_name}' (#{a_pos}) should be BEFORE '{b_name}' (#{b_pos})"
            )
        else:
            satisfied.append(f"OK: {a_name} (#{a_pos}) before {b_name} (#{b_pos})")

    # Group multi-plugin families (3+ plugins sharing prefix)
    groups: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for i, p in enumerate(plugins):
        g = group_key(p)
        groups[g].append((i + 1, p))

    multi = {k: v for k, v in groups.items() if len(v) >= 3}
    multi_sorted = sorted(multi.items(), key=lambda x: (-len(x[1]), x[0]))

    # Known critical manual checks
    critical_pairs = [
        ("GoldbrandReforged", "TheHennigbrand", "Goldbrand before Hennigbrand"),
        ("Merged Objects", "VFWE_merged_objects_fix", "Merged Objects before VFWE fix"),
        ("VFWE_merged_objects_fix", "Merged Objects", "WRONG if VFWE before merge"),
        ("Odai - Lifeblood", "OLOB", "Odai before OLOB patch"),
        ("R3 - Core", "R3 - Optional", "RRR core before optional"),
        ("Holidays Across Tamriel - Vvardenfell.esp", "Holamayan", "HAT base before RR patch"),
        ("Better Bodies", "Divine Eater", "BB before Divine Eater"),
        ("Better Clothes Complete", "Bodypart Race Fix", "BCC before bodypart fix"),
        ("Uvirith's Legacy_3.53", "UL_-_OAAB_Tel_Mora", "UL before Tel Mora patch"),
        ("WhiteSuran2", "Temple Master", "White Suran before Temple Master"),
        ("BCOM Rocky", "Caldera Priory", "BCOM Rocky before Priory"),
    ]

    critical_lines: list[str] = []
    for a_pat, b_pat, label in critical_pairs:
        a_name, a_pos = find_plugin(a_pat, idx, plugins)
        b_name, b_pos = find_plugin(b_pat, idx, plugins)
        if a_name and b_name:
            ok = a_pos < b_pos
            critical_lines.append(
                f"{'OK' if ok else 'BAD'} [{label}] {a_name} (#{a_pos}) vs {b_name} (#{b_pos})"
            )
        elif a_name or b_name:
            critical_lines.append(f"SKIP [{label}] only one present")

    lines: list[str] = []
    lines.append("LOAD ORDER GROUP AUDIT (post mlox/plox)")
    lines.append(f"Source: {LOADORDER}")
    lines.append(f"Plugins: {len(plugins)}")
    lines.append("")
    lines.append("=" * 72)
    lines.append(f"MLOX ORDER VIOLATIONS ({len(violations)} found, both plugins installed)")
    lines.append("=" * 72)
    for v in sorted(violations, key=str.lower)[:200]:
        lines.append(v)
    if len(violations) > 200:
        lines.append(f"... and {len(violations) - 200} more")
    lines.append("")
    lines.append("=" * 72)
    lines.append("CRITICAL MANUAL CHECKS")
    lines.append("=" * 72)
    lines.extend(critical_lines)
    lines.append("")
    lines.append("=" * 72)
    lines.append("MULTI-PLUGIN FAMILIES (3+ plugins — verify base/patch order top-to-bottom)")
    lines.append("=" * 72)

    for gname, items in multi_sorted[:80]:  # list of (name, items) tuples
        lines.append("")
        lines.append(f"--- {gname} ({len(items)} plugins) ---")
        for pos, name in sorted(items, key=lambda x: x[0]):
            lines.append(f"  {pos:4d}  {name}")

    # Flag families where patch-like names load before base-like
    lines.append("")
    lines.append("=" * 72)
    lines.append("SUSPICIOUS IN-GROUP ORDER (patch/patch keywords before base)")
    lines.append("=" * 72)
    patch_words = ("patch", "fix", "addon", "add-on", "compat", "merged", "definition")
    base_words = ("base", "core", "main", "master", "data.esm")
    suspicious = []
    for gname, items in multi.items():
        sorted_items = sorted(items, key=lambda x: x[0])
        for i, (pos, name) in enumerate(sorted_items):
            nl = name.lower()
            if any(w in nl for w in patch_words):
                # check if any 'base' plugin in same group loads AFTER this
                for pos2, name2 in sorted_items[i + 1 :]:
                    n2 = name2.lower()
                    if any(w in n2 for w in base_words) or (
                        gname.lower().split()[0] in n2 and "patch" not in n2 and "fix" not in n2
                    ):
                        suspicious.append(
                            f"{gname}: '{name}' (#{pos}) loads BEFORE '{name2}' (#{pos2})"
                        )
                        break
    for s in suspicious[:60]:
        lines.append(s)
    if not suspicious:
        lines.append("(none flagged by heuristic)")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"Violations: {len(violations)}")
    print(f"Critical checks: {len(critical_lines)}")
    print(f"Multi-plugin families: {len(multi)}")


if __name__ == "__main__":
    main()
