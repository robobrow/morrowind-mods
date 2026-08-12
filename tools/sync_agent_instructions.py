#!/usr/bin/env python3
"""Sync canonical Morrowind agent instructions.

Edit docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md (single source), then run:

    python tools/sync_agent_instructions.py

Outputs:
  - .github/copilot-instructions.md  — full body (Copilot twin)
  - .cursor/rules/mo2-loadorder.mdc — thin always-on pointer to the canonical doc
    (Cursor should not duplicate the full Morrowind ruleset)
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "docs" / "KADO_MORROWIND_AGENT_INSTRUCTIONS.md"
CURSOR_OUT = ROOT / ".cursor" / "rules" / "mo2-loadorder.mdc"
COPILOT_OUT = ROOT / ".github" / "copilot-instructions.md"

CURSOR_POINTER = """---
description: Morrowind MO2 — pointer to canonical Kado agent instructions
alwaysApply: true
---

# Morrowind / MO2 (Kado profile) — rule pointer

For **all** Morrowind modding work in this workspace (left-panel modlist, right-panel load order, patches, Nexus research, tes3cmd, TES3Merge, Census/playtest debugging, Kado ESP format, standalone-vs-BCOM, etc.):

**Read and follow:** [`docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md`](../../docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md)

That file is the **canonical** Morrowind agent instructions. Do **not** keep a second full copy of those rules here.

Quick hard stops (details in the canonical doc):

1. **Never** run `tes3cmd dump --raw-with-header` on live plugins (destroys them → 324-byte empty stub).
2. **Never** hand-edit live MO2 `profiles/Kado/modlist.txt`, `loadorder.txt`, or `Morrowind.ini` while MO2 is open — use working docs + apply/restore workflows in the canonical doc.
3. Left panel ≠ right panel; panel-scope discipline applies.
4. After editing the canonical doc, run `python tools/sync_agent_instructions.py` (refreshes the Copilot twin).

Audience twin for GitHub Copilot: [`.github/copilot-instructions.md`](../../.github/copilot-instructions.md) (full body synced from the canonical doc).
"""

COPILOT_AUDIENCE = (
    "> **Audience:** GitHub Copilot. "
    "Canonical source: [`docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md`](../docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md). "
    "Cursor always-on rule is a thin pointer: [`.cursor/rules/mo2-loadorder.mdc`](../.cursor/rules/mo2-loadorder.mdc).\n\n"
)


def main() -> None:
    if not CANONICAL.is_file():
        raise SystemExit(f"Missing canonical source: {CANONICAL}")

    body = CANONICAL.read_text(encoding="utf-8")
    if not body.endswith("\n"):
        body += "\n"

    CURSOR_OUT.parent.mkdir(parents=True, exist_ok=True)
    COPILOT_OUT.parent.mkdir(parents=True, exist_ok=True)

    CURSOR_OUT.write_text(CURSOR_POINTER, encoding="utf-8", newline="\n")
    COPILOT_OUT.write_text(COPILOT_AUDIENCE + body, encoding="utf-8", newline="\n")

    print(f"Wrote {CURSOR_OUT.relative_to(ROOT)} (thin pointer, {len(CURSOR_POINTER.splitlines())} lines)")
    print(f"Wrote {COPILOT_OUT.relative_to(ROOT)} (full body, {len((COPILOT_AUDIENCE + body).splitlines())} lines)")


if __name__ == "__main__":
    main()
