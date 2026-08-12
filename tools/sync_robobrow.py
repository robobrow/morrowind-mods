#!/usr/bin/env python3
"""
Sync FF7 Party Tactics work from this Morrowind workspace to
robobrow/ff7-pc-autobattle-mod, and report Morrowind origin status.

Default clone path: %%USERPROFILE%%\\source\\ff7-pc-autobattle-mod

Usage:
  python tools/sync_robobrow.py              # copy + show status
  python tools/sync_robobrow.py --commit     # copy, commit if dirty
  python tools/sync_robobrow.py --push       # copy, commit if dirty, push
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

MW_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FF7_CLONE = Path.home() / "source" / "ff7-pc-autobattle-mod"
FF7_REMOTE = "https://github.com/robobrow/ff7-pc-autobattle-mod.git"

SKIP_SUFFIXES = {".obj", ".log", ".pdb", ".pyc"}
SKIP_NAMES = {"kado_tactics.log"}


def run(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, check=check, text=True)


def ensure_ff7_clone(clone: Path) -> None:
    if (clone / ".git").is_dir():
        run(["git", "fetch", "origin"], cwd=clone)
        run(["git", "checkout", "main"], cwd=clone, check=False)
        run(["git", "pull", "--ff-only", "origin", "main"], cwd=clone, check=False)
        return
    clone.parent.mkdir(parents=True, exist_ok=True)
    run(["git", "clone", FF7_REMOTE, str(clone)])


def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def sync_kado_tactics(src_kt: Path, dst_kt: Path) -> int:
    n = 0
    if not src_kt.is_dir():
        print(f"missing {src_kt}", file=sys.stderr)
        return 0
    for p in src_kt.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() in SKIP_SUFFIXES or p.name in SKIP_NAMES:
            continue
        rel = p.relative_to(src_kt)
        copy_file(p, dst_kt / rel)
        n += 1
    return n


def sync_docs(src_docs: Path, dst_docs: Path) -> int:
    n = 0
    if src_docs.is_dir():
        for p in src_docs.glob("*.md"):
            copy_file(p, dst_docs / p.name)
            n += 1
    qi = MW_ROOT / "tools" / "ff7" / "QUEUE_INSERT.md"
    if qi.is_file():
        copy_file(qi, dst_docs / "QUEUE_INSERT.md")
        n += 1
    return n


def refresh_7h_support(src_kt: Path, clone: Path) -> int:
    n = 0
    for name in ("KadoTactics.dll", "KadoTactics.ini"):
        s = src_kt / name
        if not s.is_file():
            continue
        targets = [
            clone / "mods" / "Kado_Party_Tactics" / "Tactics" / "Support" / name,
            clone / "mods" / "Kado_Party_Tactics" / "Tactics" / "Support" / "hext" / name,
        ]
        if name.endswith(".dll"):
            targets.append(clone / "mods" / "Kado_Party_Tactics" / name)
        for t in targets:
            if t.parent.is_dir() or name.endswith(".dll"):
                copy_file(s, t)
                n += 1
    return n


def git_dirty(clone: Path) -> bool:
    r = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=str(clone),
        check=True,
        capture_output=True,
        text=True,
    )
    return bool(r.stdout.strip())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--clone",
        type=Path,
        default=Path(os.environ.get("FF7_AUTO_CLONE", str(DEFAULT_FF7_CLONE))),
        help="Local clone of ff7-pc-autobattle-mod",
    )
    ap.add_argument("--commit", action="store_true", help="Commit if the FF7 clone is dirty")
    ap.add_argument("--push", action="store_true", help="Commit (if needed) and push FF7 clone")
    ap.add_argument(
        "--message",
        default="chore: sync Support build from Morrowind workspace",
        help="Commit message for --commit/--push",
    )
    args = ap.parse_args()
    if args.push:
        args.commit = True

    ensure_ff7_clone(args.clone)

    src_kt = MW_ROOT / "tools" / "ff7" / "kado_tactics"
    n_kt = sync_kado_tactics(src_kt, args.clone / "kado_tactics")
    n_docs = sync_docs(MW_ROOT / "docs" / "ff7", args.clone / "docs")
    n_7h = refresh_7h_support(src_kt, args.clone)
    print(f"synced kado_tactics files={n_kt} docs={n_docs} 7h_copies={n_7h}")
    print(f"ff7 clone: {args.clone}")

    run(["git", "status", "-sb"], cwd=args.clone)

    if args.commit and git_dirty(args.clone):
        run(["git", "add", "-A"], cwd=args.clone)
        run(["git", "commit", "-m", args.message], cwd=args.clone)
        print("committed")
    elif args.commit:
        print("ff7 clone clean — nothing to commit")

    if args.push:
        r = subprocess.run(
            ["git", "push", "origin", "HEAD"],
            cwd=str(args.clone),
            check=False,
            text=True,
        )
        if r.returncode != 0:
            print("push failed", file=sys.stderr)
            return r.returncode
        print("pushed (or already up to date)")

    # Morrowind repo tip
    print("--- Morrowind workspace ---")
    run(["git", "remote", "-v"], cwd=MW_ROOT)
    run(["git", "status", "-sb"], cwd=MW_ROOT)
    print("Rollback FF7: cd", args.clone, "&& git log && git checkout <sha> -- kado_tactics/")
    print("Rollback Morrowind docs: git checkout <sha> -- <path>  (origin/main)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
