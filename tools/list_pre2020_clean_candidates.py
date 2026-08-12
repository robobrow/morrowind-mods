#!/usr/bin/env python3
"""Strong pre-2020 LO plugins + readme skip filter for cleaning candidates."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")
LO = Path(
    r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"
)
OUT = Path(__file__).resolve().parents[1] / "bs files" / "CLEANING_PRE2020_CANDIDATES.txt"

NEVER_SUB = (
    "kado ",
    "merged objects",
    "julan ",
    "ks_julan",
    "patch for purists",
    "morrowind.esm",
    "tribunal.esm",
    "bloodmoon.esm",
)

STRONG_NOCLEAN = re.compile(
    r"do\s+not\s+clean|don'?t\s+clean|never\s+clean|do\s+not\s+use\s+testool|"
    r"testool\s+will\s+break|doesn'?t\s+need\s+it.*clean|"
    r"already\s+cleaned\s+using|already\s+been\s+cleaned|"
    r"has\s+been\s+cleaned\s+with|cleaned\s+with\s+(?:tes3cmd|testool|ee\b|enchanted)|"
    r"pre-?cleaned|no\s+need\s+to\s+clean|cleaned\s+with\s+morrowind\s+enchanted",
    re.I,
)
FALSE = re.compile(
    r"clean\s+your\s+save|save\s+game|mud\s+bath|dirty\s+muriel|stinkers",
    re.I,
)
SKIP_DIRS = {"meshes", "textures", "icons", "mwse", "sound", "music", "fonts", "bookart"}


def folder_docs(d: Path) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    if not d.is_dir():
        return out
    for p in d.rglob("*"):
        if p.suffix.lower() not in {".txt", ".md", ".html", ".htm", ".rtf"}:
            continue
        if any(part.lower() in SKIP_DIRS for part in p.parts):
            continue
        try:
            t = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if len(t) > 400_000:
            continue
        out.append((p.name, t))
    return out


def parse_age(meta: Path) -> tuple[datetime | None, str]:
    if not meta.exists():
        return None, ""
    t = meta.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"nexusLastModified=(.+)", t)
    if m:
        try:
            return datetime.fromisoformat(m.group(1).replace("Z", "+00:00")), "nexusLastModified"
        except ValueError:
            pass
    m = re.search(r"installationFile=(.+)", t)
    if m:
        um = re.search(
            r"-(\d{9,10})(?:\.rar|\.7z|\.zip|$)", m.group(1).strip(), re.I
        )
        if um:
            try:
                ts = int(um.group(1))
                if ts > 1_000_000_000:
                    return (
                        datetime.fromtimestamp(ts, tz=timezone.utc),
                        "download_unix",
                    )
            except ValueError:
                pass
    return None, ""


def main() -> None:
    enabled = {
        l.strip().lower(): l.strip()
        for l in LO.read_text(encoding="utf-8", errors="replace").splitlines()
        if l.strip() and not l.startswith("#")
    }

    by_plug: dict[str, tuple] = {}
    for d in MODS.iterdir():
        if not d.is_dir():
            continue
        age, src = parse_age(d / "meta.ini")
        if age is None:
            continue
        for p in d.rglob("*"):
            if p.suffix.lower() not in {".esp", ".esm"}:
                continue
            key = p.name.lower()
            if key not in enabled:
                continue
            row = (age, src, enabled[key], d.name, p)
            if key not in by_plug or age < by_plug[key][0]:
                by_plug[key] = row

    cutoff = datetime(2020, 1, 1, tzinfo=timezone.utc)
    pre = sorted(
        (r for r in by_plug.values() if r[0] < cutoff),
        key=lambda x: x[0],
    )

    candidates: list[str] = []
    skipped: list[str] = []
    lines = [
        "STRONG PRE-2020 CLEANING CANDIDATES (Nexus/meta date < 2020-01-01)",
        "=" * 72,
        f"Generated: {datetime.now().isoformat(timespec='seconds')}",
        f"Strong pre-2020 plugins in LO: {len(pre)}",
        "",
        "SKIP = do not clean (docs / already Clean_* / Kado / Julan / PfP)",
        "CANDIDATE = OK to spot-clean via Mash-from-MO2 (tes3cmd)",
        "",
    ]

    for age, src, plug, folder, path in pre:
        pl = plug.lower()
        skip_reason = None
        if pl.startswith("clean_"):
            skip_reason = "already Clean_* variant"
        elif any(s in pl for s in NEVER_SUB):
            skip_reason = "never-clean pattern (Kado/Julan/PfP/masters)"
        else:
            hits = []
            for docname, text in folder_docs(MODS / folder):
                for m in STRONG_NOCLEAN.finditer(text):
                    sn = re.sub(
                        r"\s+",
                        " ",
                        text[max(0, m.start() - 60) : m.end() + 100],
                    ).strip()
                    if FALSE.search(sn):
                        continue
                    hits.append((docname, sn[:200]))
                    break
                if hits:
                    break
            if hits:
                sn0 = hits[0][1].lower()
                if re.search(
                    r"do\s+not\s+clean|don'?t\s+clean|never\s+clean|testool\s+will\s+break",
                    sn0,
                ):
                    skip_reason = f"DO NOT CLEAN — {hits[0][0]}: {hits[0][1][:120]}"
                else:
                    skip_reason = (
                        f"already cleaned claim — {hits[0][0]}: {hits[0][1][:120]}"
                    )

        if skip_reason:
            status = "SKIP"
            skipped.append(f"{plug} ({skip_reason[:80]})")
        else:
            status = "CANDIDATE"
            candidates.append(plug)

        lines.append(f"[{status}] {age.date()}  {plug}")
        lines.append(f"  folder: {folder}  date_src: {src}")
        if skip_reason:
            lines.append(f"  reason: {skip_reason}")
        lines.append("")

    lines += [
        "",
        "=" * 72,
        f"CANDIDATE COUNT: {len(candidates)}",
        f"SKIP COUNT: {len(skipped)}",
        "",
        "CLEAN THESE (Mash from MO2 → Clean with tes3cmd), one at a time:",
        "-" * 72,
    ]
    for i, p in enumerate(candidates, 1):
        lines.append(f"  {i:2d}. {p}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"Candidates: {len(candidates)}  Skipped: {len(skipped)}")
    for i, p in enumerate(candidates, 1):
        print(f"  {i:2d}. {p}")


if __name__ == "__main__":
    main()
