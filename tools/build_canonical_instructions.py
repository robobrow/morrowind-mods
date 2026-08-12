#!/usr/bin/env python3
"""One-time builder for docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md from legacy split files."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COPILOT = ROOT / ".github" / "copilot-instructions.md"
OUT = ROOT / "docs" / "KADO_MORROWIND_AGENT_INSTRUCTIONS.md"

START = "## Right Panel Load Order (Kado profile)"
END = "## Modlist Sync Rules"

RIGHT_PANEL = r"""## Right Panel Load Order (Kado profile)

### Never modify (MO2 owns these while running)

- `profiles/Kado/loadorder.txt`
- `profiles/Kado/modlist.txt`
- `profiles/Kado/lockedorder.txt`
- `profiles/Kado/Morrowind.ini`

Editing live profile files while MO2 is open does not stick and fights MO2's in-memory state.

### Two live files + one backup source (why apply matters)

MO2 Morrowind load order lives in **three places** that must agree after we patch:

| # | Path | Role |
|---|------|------|
| 1 | `loadorder.txt.{stamp}` | **Patch source** — dated backup we edit (never patch live files directly) |
| 2 | `loadorder.txt` | Live profile backup/restore format |
| 3 | `Morrowind.ini` → `[Game Files]` `GameFile0=`… | What MO2 **right pane shows** and what the **game loads** |

**Restore backup updates `loadorder.txt` only (place 2).** Place 3 stays stale unless synced — the right pane then looks wrong even when place 2 is correct.

**Canonical fix — one command, both live files:**

```powershell
python tools/apply_profile_loadorder.py --source loadorder.txt.YYYY_MM_DD_HH_MM_SS
```

- **Requires MO2 fully closed** (script checks; exits if ModOrganizer is running).
- Writes **both** live `loadorder.txt` and live `Morrowind.ini` `[Game Files]` from the patched backup.
- Creates `loadorder.txt.bak_apply_{stamp}` and `Morrowind.ini.bak_apply_{stamp}` before overwriting.
- Verifies plugin count matches, required/forbidden plugins, merge-tail order, `Julan in the Crystal City.ESP` last.

**Do not** hand-edit live `loadorder.txt` or `Morrowind.ini` while MO2 is open — MO2 overwrites them on exit.

**Legacy / partial sync** (only if `loadorder.txt` is already correct but ini is stale):

`python tools/sync_morrowind_ini_from_loadorder.py [--source loadorder.txt.{stamp}]`

Prefer **`apply_profile_loadorder.py`** after every patch — it always aligns places 2 and 3 from place 1.

`lockedorder.txt` is lock flags only (often empty); **not** plugin order. MO2 Restore needs a **three-file stamp** (`loadorder.txt`, `lockedorder.txt`, `plugins.txt`) for backup UI — that is separate from the live apply step.

### Patch workflow

1. User creates a **dated backup** in MO2 (Plugins → Create Backup) or provides an existing `loadorder.txt.YYYY_MM_DD_HH_MM_SS`.
2. Agent patches **that backup file** (writes a **new** dated `loadorder.txt.{stamp}`; copy paired `lockedorder.txt.{same stamp}` binary if making MO2-visible Restore backups).
3. User **closes MO2 completely**.
4. Agent runs apply (aligns live profile — **always do this after patching**):

   ```powershell
   python tools/apply_profile_loadorder.py --source loadorder.txt.{stamp}
   ```

5. User opens MO2 → Plugins tab → **F5** if stale → verify checks below → **Create Backup** → **TES3Merge**.

**Never apply while MO2 is open** — MO2 keeps stale order in memory and saves it back on exit, undoing disk edits.

**Agent:** when the user asks to apply load-order changes, run `apply_profile_loadorder.py` yourself (after confirming MO2 is closed). Do not only patch the backup and tell the user to sync manually unless apply fails.

### Source / output paths

- Profile folder: `C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\`
- **Apply tool (live sync):** `python tools/apply_profile_loadorder.py --source loadorder.txt.{stamp}`
- Patch source pointer: `bs files/LOADORDER_PATCH_SOURCE.txt`
- Latest patched output: `bs files/LOADORDER_LATEST_BACKUP.txt`

### Cluster patch scripts (write new dated backup; then apply)

| Script | Purpose |
|--------|---------|
| `tools/patch_loadorder_2026_07_03.py` | Main blocks (TOTSP, Wares, Balmora, Vivec, tail, …) |
| `tools/patch_light_fire_totsp_cluster.py` | TOTSP core, lighting tail, Caldera/GITD/Glowing Mines |
| `tools/patch_julan_companion_cluster.py` | Julan patches tethered to parent mods; companion block |
| `tools/patch_ui_hud_cluster.py` | UI/HUD/travel/hygiene |
| `tools/patch_body_head_cluster.py` | Khajiit/hair/CAJ pre-merge tail |
| `tools/patch_gnisis_cag_cluster.py` | CAG + EE_Gnisis patch + Mamaea Awakened band after Entertainers |
| `tools/patch_visual_loadorder_cluster.py` | Flora Glow / Vurt BC band; BoV water patch before Landmarks |
| `tools/patch_nineholes_cluster.py` | Nine-holes locations after town overhauls; Suran omitted if disabled |
| `tools/patch_wthk_suran_cluster.py` | What The Heart Kneads before White Suran MD (WS patch unchanged) |
| `tools/patch_loadorder_optimize.py` | Straggler grouping (wells, MTC, collectibles, Suran exterior, crafting) |
| `tools/patch_companion_children_cluster.py` | Julan tethers, companion block, CoM satellites, tail lock |
| `tools/patch_settlement_cluster.py` | Settlement hub grouping (Gravemarket, Suran exterior, Seyda band) |
| `tools/patch_straggler_hubs.py` | Post-Landmarks stragglers to proper hubs (TOTSP, Propylon, Muffinwind, etc.) |
| `tools/patch_stragglers_pass2.py` | CRF reunion, DoO script fix, Psy/IWM, Solstheim satellites, SSE cluster |
| `tools/patch_stragglers_pass3.py` | Sotha Sil band (Tirram -> SSE -> SSH -> Clockwork -> Dwemer -> Wake) |
| `tools/patch_uncharted_ship_cluster.py` | Uncharted Artifacts after Ashfront Shipwrecks patch |
| `tools/patch_treasure_hunting_band.py` | WRYG, Relic Hunter, Find Jiub, Tools/collectibles after Uncharted |
| `tools/patch_section_cohesion.py` | Tier A dungeon/Suran/Tel Mora cohesion (koalcave, Lonely Lady, Scent, White Wave, LGNPC TM patch) |
| `tools/patch_early_aatl_caldera.py` | Pass 1/3: AATL alternates before DD_Caldera / Caldera hub |
| `tools/patch_early_bodies_lift.py` | Pass 2/3: Better Bodies → Psy uniques before tw_cloud / Ebonheart |
| `tools/patch_early_mwse_flora.py` | Pass 3/3: MWSE survival early lift + flora visual before AATL |
| `tools/run_early_framework_patches.py` | Chain all three early-framework passes (1→2→3) |
| `tools/patch_travel_voice_cluster.py` | Waterfalls after minecarts; voice band; birthsign stack; Expanded Sounds pair |
| `tools/patch_collectible_cohesion.py` | Shinies LL/urns; book-jackets→UL→Daggerfall; CREEPING→UL; Gull Racer; RealTimeBlocking; shrine/ring |
| `tools/patch_lgnpc_teluvirith_pax.py` | LGNPC TelUvirith before Pax Redoran (mlox + Pax readme) |
| `tools/audit_settlements.py` | Settlement straggler / hub order report |

Each cluster script outputs `loadorder.txt.{new_stamp}` under the profile folder. **Always follow with `apply_profile_loadorder.py`.**

### Good user saves (2026-07-03)

- `loadorder.txt.2026_07_03_10_49_52` + paired lockedorder — OK to use as patch source
- `loadorder.txt.2026_07_03_10_49_58` + paired lockedorder — OK to use as patch source

### Verify after apply (MO2 Plugins tab)

- `BalmoraGravemarket.ESP` → found
- `MarbledZafirbel` / `OAABBrotherJunipersTwinLamps_MarbledZafirbelBay_patch` → **NOT** found
- Last plugin → `Julan in the Crystal City.ESP`
- Plugin count in UI matches backup (~788–790)

If the right pane still looks wrong: **F5** on Plugins tab. **Do not Restore an old backup** or MO2 will overwrite good files on exit.

### Do not restore (pre-fix / stale backups)

- `10_47_57`, `03_47_44`, `03_49_59`, `03_50_28` — orphans at tail, missing BalmoraGravemarket chain

### MO2 backup format (Restore UI)

MO2 Restore requires **three files with the same stamp** in the profile folder:
- `loadorder.txt.{stamp}`
- `lockedorder.txt.{stamp}`
- `plugins.txt.{stamp}` (often empty for Morrowind)

Script-only loadorder+lockedorder backups **will not appear** in MO2 Restore.

**Trick:** `--into-stamp 2026_07_03_10_49_58` patches an existing MO2-visible backup in place.

- First line: `# This file was automatically generated by Mod Organizer.`
- UTF-8, **CRLF** line endings, trailing newline after last plugin
- No UTF-8 BOM
- Paired `lockedorder.txt.{same stamp}` copied **binary** from source backup
- Patch tool: `write_mo2_loadorder()` + `validate_mo2_loadorder_format()`

### Left pane (orphan cleanup)

Disable plugin on mod folders for orphans removed from loadorder (standalone Even Seedier, Marbled Zafirbel TL patch).

### Audit / sweep scripts (after patches; MO2 closed for apply)

| Script | Purpose |
|--------|---------|
| `tools/final_loadorder_sweep.py` | Per-plugin readme + analysis + mlox + neighbor cross-check |
| `tools/final_gap_audit.py` | mlox CONFLICT, merge tail, groundcover, risky pairs |
| `tools/audit_loadorder_full.py` | Manual rules vs live docs |
| `tools/audit_loadorder_groups.py` | mlox ORDER groups |
| `tools/mlox_user_sweep.py` | mlox_user_suggested ORDER pairs |

Reports land in `bs files/` (`FINAL_AUDIT_SUMMARY_*.txt`, `FINAL_LOADORDER_SWEEP_*.txt`, etc.).

Playtest gate: [bs files/master morrowind modding testing.txt](bs%20files/master%20morrowind%20modding%20testing.txt) PRE-FLIGHT.

### BSA registration (`Morrowind.ini` → `[Archives]`)

- **MO2 closed** before editing profile `Morrowind.ini` (or run `python tools/register_profile_bsas.py`).
- **Vanilla:** `Morrowind.bsa`, `Tribunal.bsa`, `Bloodmoon.bsa` (game `Data Files/`).
- **Mod BSAs:** only register `.bsa` files that exist on disk **and** match an **enabled** plugin in `loadorder.txt` (e.g. `MW_Children_1_0.bsa` ↔ `MW_Children_1_0.esm`).
- **Tamriel_Data / OAAB_Data:** this install uses **loose meshes/textures** under the mod folders — **no** `Tamriel_Data.bsa` or `OAAB_Data.bsa` in `C:\Games\Morrowind mods\Mods`. MO2 VFS serves loose assets; no `[Archives]` entry needed unless you switch to a BSA-pack variant later.
- `apply_profile_loadorder.py` syncs `[Game Files]` only — it does **not** touch `[Archives]`. Re-run `register_profile_bsas.py` after enabling a mod that ships a `.bsa`.
- Profile `[General]` `TryArchiveFirst=0` (prefer newer / loose over archive) is correct for MO2.

"""


def main() -> None:
    copilot = COPILOT.read_text(encoding="utf-8")
    lines = copilot.splitlines()
    if lines[0].startswith("# Morrowind"):
        body = "\n".join(lines[1:]).lstrip("\n")
    else:
        body = copilot

    si = body.find(START)
    ei = body.find(END)
    if si == -1 or ei == -1:
        raise SystemExit("section markers not found in copilot-instructions.md")

    body = body[:si] + RIGHT_PANEL + "\n" + body[ei:]

    body = body.replace(
        "- **Cursor rule (right panel)**: [.cursor/rules/mo2-loadorder.mdc](../.cursor/rules/mo2-loadorder.mdc) — always-on; cluster script table lives there.\n",
        "- **Agent instructions (sync pair)**: [docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md](docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md) — canonical source; run `python tools/sync_agent_instructions.py` after edits.\n",
    )
    body = body.replace(
        "- [.cursor/rules/mo2-loadorder.mdc](../.cursor/rules/mo2-loadorder.mdc): Right-panel Kado workflow (Cursor always-on).\n",
        "- [docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md](docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md): Canonical agent instructions (Cursor + Copilot sync pair).\n",
    )
    body = body.replace(
        "  - **Patch via dated backups + `apply_profile_loadorder.py`** — see **Right Panel Load Order** and `.cursor/rules/mo2-loadorder.mdc`",
        "  - **Patch via dated backups + `apply_profile_loadorder.py`** — see **Right Panel Load Order (Kado profile)**",
    )

    canonical = "# Morrowind Modding Environment Instructions\n\n" + body.strip() + "\n"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(canonical, encoding="utf-8", newline="\n")
    print(f"Wrote {OUT} ({len(canonical.splitlines())} lines)")


if __name__ == "__main__":
    main()
