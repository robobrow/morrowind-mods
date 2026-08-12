#!/usr/bin/env python3
"""Kado Seyda stability patches (2026-07-06).

Kado Arrille Trapdoor Flicker Fix — MWSE-only (no ESP).
ESP cell DELEs against stale Morrowind/SNDLS FRMR indices caused Warnings.txt
"missing in master file" spam and Seyda Neen CTDs after SNDLS + IIE rebuilt those cells.

Run: python tools/kado_seyda_stability_patches_2026_07_06.py
"""
from __future__ import annotations

from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")
ARRILLE_MOD = MODS / "Kado Arrille Trapdoor Flicker Fix"
ARRILLE_ESP = "Kado Arrille Trapdoor Flicker Fix.ESP"
LUA_REL = Path("MWSE") / "mods" / "KadoArrilleTrapdoor" / "main.lua"


def ensure_meta(mod_dir: Path) -> None:
    meta = mod_dir / "meta.ini"
    if meta.exists():
        return
    meta.write_text(
        "[General]\n"
        "gameName=Morrowind\n"
        "modid=0\n"
        "version=d2026.7.12\n"
        "newestVersion=\n"
        "category=0\n"
        "nexusFileStatus=1\n"
        "repository=Local\n",
        encoding="utf-8",
    )


def build_arrille_mwse_only() -> None:
    ARRILLE_MOD.mkdir(parents=True, exist_ok=True)
    esp = ARRILLE_MOD / ARRILLE_ESP
    if esp.is_file():
        esp.unlink()
        print(f"Removed broken ESP: {esp}")
    lua = ARRILLE_MOD / LUA_REL
    if not lua.is_file():
        raise FileNotFoundError(f"Missing MWSE script: {lua}")
    ensure_meta(ARRILLE_MOD)
    print(f"MWSE-only mod OK: {lua}")


def main() -> int:
    build_arrille_mwse_only()
    print("  No ESP — disable/remove Kado Arrille Trapdoor Flicker Fix.ESP from load order if still enabled.")
    print("  Left-panel mod folder stays enabled for MWSE/mods/KadoArrilleTrapdoor/main.lua")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
