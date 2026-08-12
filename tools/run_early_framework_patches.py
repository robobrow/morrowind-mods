#!/usr/bin/env python3
"""Run early-framework passes 1→2→3 in sequence on one loadorder source.

Writes final loadorder.txt.{stamp} from pass 3 only; intermediate stamps from each pass.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
TOOLS = Path(__file__).resolve().parent


def run_step(script: str, source: Path) -> Path:
    proc = subprocess.run(
        [sys.executable, str(TOOLS / script), "--source", str(source)],
        capture_output=True,
        text=True,
        cwd=str(TOOLS.parent),
    )
    print(proc.stdout, end="")
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(f"{script} failed (exit {proc.returncode})")
    out_name: str | None = None
    for line in proc.stdout.splitlines():
        if line.startswith("Wrote loadorder.txt."):
            out_name = line.split("Wrote ", 1)[1].strip()
            break
    if not out_name:
        raise SystemExit(f"{script} did not report output backup name")
    out = PROFILE / out_name
    if not out.exists():
        raise SystemExit(f"Expected backup missing: {out}")
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=PROFILE / "loadorder.txt")
    args = parser.parse_args()
    source = args.source if args.source.is_absolute() else PROFILE / args.source

    print("=== Pass 1/3: AATL before Caldera ===")
    after1 = run_step("patch_early_aatl_caldera.py", source)
    print(f"\n=== Pass 2/3: bodies lift (from {after1.name}) ===")
    after2 = run_step("patch_early_bodies_lift.py", after1)
    print(f"\n=== Pass 3/3: MWSE + flora (from {after2.name}) ===")
    final = run_step("patch_early_mwse_flora.py", after2)
    print(f"\nFinal backup: {final.name}")
    print(f"Apply: python tools/apply_profile_loadorder.py --source {final.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
