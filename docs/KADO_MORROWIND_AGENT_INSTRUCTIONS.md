# Morrowind Modding Environment Instructions

You are assisting with a highly structured Morrowind modding environment. The goal is to maintain a stable, performance-optimized, and visually consistent load order using `mlox`, `MWSE`, and `MGE XE`. We are currently editing the modlist that is sorted and tweaked via the **MO2** (Mod Organizer 2) application.


## Document map (read this first)

| Topic | Section |
|-------|---------|
| Destructive tes3cmd flag | [tes3cmd safety](#tes3cmd-safety-critical--data-loss) |
| Left vs right MO2 panels | [MO2 Two-Panel Structure](#mo2-two-panel-structure-overwrite-order-vs-load-order) |
| Building Kado patch ESPs | [Kado Patch ESP Format](#kado-patch-esp-format-critical) |
| Standalone cities (not BCOM) | [Standalone City Mods Strategy](#important-standalone-city-mods-strategy-not-bcom) |
| Sources of truth / tools | [Architecture & Source of Truth](#architecture--source-of-truth) |
| Right-panel load order apply | [Right Panel Load Order](#right-panel-load-order-kado-profile) |
| Left-panel display vs file reverse | [Modlist Display Order vs MO2 File Order](#modlist-display-order-vs-mo2-file-order-critical) |
| Working docs / never write live MO2 files | [Working Documents & MO2 Sync](#working-documents--mo2-sync-critical) |
| Modlist brevity / naming | [Modlist Sync Rules](#modlist-sync-rules) |
| Nexus research rate limits | [Mod Info Sources & Nexus](#mod-info-sources--nexus) |
| Live docs to keep in sync | [Live Documents & Sync Discipline](#live-documents--sync-discipline) |
| MO2 auto-rewriting modlist | [Modlist.txt File Integrity](#critical-modlisttxt-file-integrity--mo2-auto-rewriting) |
| Intimate left-panel sort | [Intimate Section Sort Workflow](#intimate-section-sort-workflow-left-panel-optimization) |

**Canonical file:** this document (docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md).  
**Created:** 2026-07-03 (filesystem). Expanded from earlier root .cursorules (2026-01-28) + profile workflows.  
**Sync:** edit here, then python tools/sync_agent_instructions.py — refreshes Copilot twin; Cursor rule is a thin pointer to this file.

**Binary plugins:** never hand-build TES3 `.esp` headers — copy an existing `tools/*_patch.py` template and verify with `tes3cmd dump --head` (see § Kado Patch ESP Format).

## tes3cmd safety (CRITICAL — data loss)

**Never run `tes3cmd dump --raw-with-header` against a live plugin** under `C:\Games\Morrowind mods\Mods\`, Overwrite, profile backups you still need, or game `Data Files\` plugins you care about.

- That flag **destructively rewrites** the target to a **324-byte empty header** (`Author: tes3cmd`, `Description: (generated)`, `N_Records: 0`). Reproduced 2026-07-26: live content mods wiped mid-scan.
- Capturing stdout in PowerShell (`$x = & tes3cmd dump --raw-with-header $esp`) does **not** make it safe — the file on disk is still destroyed.
- **Safe inspect:** `tes3cmd dump --head`, `tes3cmd dump --type …`, string scans via Python/`Select-String` on a **copy**.
- **If you need raw bytes for a new patch:** copy the plugin to `bs files\_tmp_*\` (or similar) first, run `--raw-with-header` only on that copy, or use existing `tools/*_patch.py` templates that already isolate I/O.
- Subagents and shell one-liners must follow this rule. Prefer copying into `_tmp_` before any raw dump.

Incident note: `bs files/RECENT_INSTALLS_COMPAT_CENSUS_2026_07_26.txt` (stub wipe + Mash/download restore).

## MO2 Two-Panel Structure: Overwrite Order vs Load Order

### Left Panel: **OVERWRITE ORDER** (Asset File Priority / Dependency System)
- **Purpose**: Manages physical mod files (textures, meshes, sounds, scripts, esm/esp files bundled in mod folders)
- **Function**: Simulates a "manual install order" — **bottom mod wins file conflicts**. Lower priority mods are overwritten by higher priority mods.
- **Key Rule**: This is a **DEPENDENCY/RELIANCE SYSTEM**, not a plugin load order.
  - Example: If Mod A's textures depend on Mod B's mesh records, Mod B must load *before* (lower in the list than) Mod A.
  - Think of it as: "What does this mod need to exist first?"
  
- **Typical Left Panel Structure** (bottom = highest priority):
  1. **DLC** (Tribunal, Bloodmoon) — everything depends on these foundations
  2. **Core Patches** (Patch for Purists, MOP, UOMP) — patch the DLC and base game
  3. **Data Packs** (Tamriel_Data, OAAB_Data, SOV_Data) — other mods depend on these records
  4. **Basic Fixes** (Adamantium Ore Fix, Dubdilla, etc.) — fix base game issues
  5. **Worldspace Masters (.esm mods)** (STOTSP, Tamriel Rebuilt, Skyrim HOTN, Project Cyrodiil) — don't depend on basic fixes, but other content mods depend on *them*
  6. **Content Mods** (towns, houses, dungeons, companions) — build on and depend on worldspace masters and data packs
  7. **Overrides/Final Tweaks** — custom mesh/texture overrides at the very bottom

- **ESM Handling in Left Panel**: ESM files bundled inside mod folders are *part of the mod package*. They don't get explicit ordering on the left panel — they're just installed as part of the mod folder. The mod folder itself is ordered by dependency.

### Right Panel: **LOAD ORDER** (Plugin Load Order)
- **Purpose**: Manages plugin files (`.esp`, `.esm`, `.esl`) — game logic and data records that must be loaded by the engine
- **Function**: Determines the **order in which plugins modify game records**. Later plugins override earlier ones.
- **Automatic Priority for ESMs**:
  - All `.esm` files automatically appear at the **top** of the right panel (they have automatic priority)
  - You can order the `.esm` files among themselves if necessary
  - All `.esp` files appear **below** the ESMs (you select which ones to activate)

### The Key Distinction
- **Left panel order = "Does Mod Y need Mod X's files to exist first?" (Dependency)**
- **Right panel order = "Which plugin overrides records last?" (Override priority)**
- **They do NOT need to match or correspond to each other** — they answer different questions

### Panel Scope Discipline (CRITICAL)
- If the task is explicitly **left-panel/modlist** work, evaluate and change the **left panel only** by default.
- Do **not** co-edit right-panel plugin order during active left-panel restructuring unless a right-panel check is strictly necessary to resolve a blocker or verify a hard dependency.
- Treat right-panel cleanup as a **separate follow-up phase** after left-panel changes stabilize.
- When right-panel implications are discovered during left-panel work, record them as deferred notes/checklist items instead of making broad simultaneous changes.

### mlox Correlation Rule (CRITICAL)
- `mlox_base.txt` is primarily **plugin-name oriented** (`.esp/.esm`) while `modlist_working.txt` uses **mod/folder names**.
- Do **NOT** rely on strict string equality between left-panel mod names and mlox rule entries.
- Always use **alias-based matching** when auditing left-panel mods against mlox rules:
  1. Mod folder name in `modlist_working.txt`
  2. Plugin filenames found inside that mod folder (`*.esp`, `*.esm`, etc.)
  3. Plugin basenames (filename without extension)
- Treat alias hits as correlation aids; prioritize explicit `ORDER/REQUIRES/CONFLICT/PATCH` semantics over loose informational mentions.
- Never move left-panel mods based on weak substring hits alone—confirm with readmes/metadata and nearby dependency context.

### Relationship Example
- Left panel: Tamriel Rebuilt mod folder > Tribunal mod folder (TR depends on base game/Tribunal)
- Right panel: Tribunal.esm, Bloodmoon.esm, TamrielRebuilt.esm, Tamriel_Data.esm (all ESMs auto-top, then TR plugin ESPs below)

## Kado Patch ESP Format (CRITICAL)

New or regenerated `.esp` patch plugins are a **third format** alongside left-panel modlist and right-panel load order. A hand-rolled TES3 header will load in-game but **fail MASH/TES3Merge** and may corrupt master lists.

### Never hand-build TES3 headers

- Do **not** invent `HEDR` / `MAST` packing (no ad-hoc string concatenation into the header block).
- A valid plugin header requires:
  - **300-byte `HEDR`**: version `1.3`, plugin (not master), author, description, `N_Records` count.
  - Each **master**: `MAST` subrecord + **8-byte `DATA`** subrecord (even if length 0).
  - File layout: `TES3` + header size + two zero dwords + header subrecords + record blocks.

### Use existing Kado patch scripts as templates

Copy structure from these tools (same write pattern):

| Script | Purpose |
|--------|---------|
| [tools/mmh_narsis_chest_patch.py](tools/mmh_narsis_chest_patch.py) | Subrecord edit in existing CONT |
| [tools/galdalior_mc_patch.py](tools/galdalior_mc_patch.py) | Minimal INFO string fix |
| [tools/caldera_helvi_chest_patch.py](tools/caldera_helvi_chest_patch.py) | New CONT cloned from vanilla via `tes3cmd --raw-with-header` (**only on temp copies** — see § tes3cmd safety) |

Regenerate with `python tools/<script>.py` into `C:\Games\Morrowind mods\Mods\Kado …` — do not commit broken ESPs from one-off header code.

### Verify before handoff

```powershell
tes3cmd dump --head "path\to\patch.esp"
```

Expect: Version **1.3**, sensible Author/Description, correct **MAST** list, `N_Records` matches body. Garbage in `HEDR` (merged text, wrong version) = rebuild from template.

Optional: MASH **Check for Errors** on the plugin after MO2 reinstall.

### Placement (same rules as other Kado fixes)

- **Left panel**: patch mod folder **below** parent mod in [modlist_working.txt](modlist_working.txt) (display order).
- **Right panel**: patch `.esp` **after** the parent plugin it overrides (e.g. `CalderaGovernorsManor.ESP` → `Kado Caldera Helvi Chest Fix.ESP`).
- Run [tools/validate_mo2_profile.py](tools/validate_mo2_profile.py) after adding Kado patch mods.

## IMPORTANT: Standalone City Mods Strategy (NOT BCOM)

**Context**: User is NOT using the BCOM (Beautiful Cities of Morrowind) mega-build. Instead, using standalone city/location mods (many by Randompal and others).

- Some standalones were originally incorporated into BCOM (improved standalone versions exist separately)
- Some BCOM patches test compatibility with both BCOM and standalone versions (patches work regardless of build choice)
- Some standalones are BCOM-compatible; some are not—compatibility is per-mod, not per-build choice
- **CRITICAL**: Many patches in mlox rules and our live docs are labeled as "BCOM patch" but ALSO work with standalone versions
  - Example: "TR Intro - BCOM patch" or "Ashfall - OLOB patch" work equally well with standalone mods
  - Do NOT skip a patch just because it says "BCOM"—check the actual patch name and test compatibility

**Compatibility Rule**: Disregard "BCOM" labels in rules. Focus on:
  1. Is the standalone mod compatible with everything else in the load order?
  2. Are dependencies met (Tamriel_Data, OAAB_Data, etc.)?
  3. Do mods edit overlapping cells/locations (conflict potential)?
  4. If a patch mentions BCOM but also tests standalone versions, it applies to both

**Patch Strategy**: When searching for patches:
  - Look for explicit patches TO the standalone mod (e.g., "Odai - OLOB patch" = works for OLOB alone)
  - Look for patches that test BOTH versions (e.g., readme states "tested with BCOM and Odai")
  - If a patch is generic enough (e.g., behavior system fixes), it applies regardless of BCOM/standalone
  - Verify in readme or patch title whether it targets individual mods or the ecosystem

## Architecture & Source of Truth

- **Dataset**: Most mod assets (meshes, textures, sounds) are in [Data Files/](Data Files/).
- **Master Mod List**: [mlox_base.txt](mlox_base.txt) is the master document for mod list order and conflicts. Refer to this file as the authoritative source for mod ordering and known conflicts. **DO NOT EDIT THIS FILE**.
- **Reference Load Order**: [message.txt](message.txt) is a master document from Randompal showing their typical load order. This document is used as a reference after mlox_base.txt and should be cross-referenced for load order when conflicts and placement issues arise. **DO NOT EDIT THIS FILE**.
- **Right panel reference**: [load_order_tweaked_compact.txt](load_order_tweaked_compact.txt) — plugin registry; patch via cluster scripts + apply (not hand-edited live files).
- **Patch source pointer**: [bs files/LOADORDER_PATCH_SOURCE.txt](bs%20files/LOADORDER_PATCH_SOURCE.txt)
- **Playtest checklist**: [bs files/master morrowind modding testing.txt](bs%20files/master%20morrowind%20modding%20testing.txt) — PRE-FLIGHT before SESSION 0.
- **Agent instructions (canonical)**: **this file** — single source for Morrowind MO2/modlist/load-order rules. After edits run `python tools/sync_agent_instructions.py` (updates `.github/copilot-instructions.md`). Cursor always-on rule (`.cursor/rules/mo2-loadorder.mdc`) is a **thin pointer** here — do not duplicate full Morrowind rules there.
- **Rule Engine**: `mlox` rules are staged in [mlox_user_suggested.txt](mlox_user_suggested.txt). Use this file to document new `ORDER`, `REQUIRES`, `CONFLICT`, and `NOTE` rules before applying them.
- **Tools**:
    - `mlox`: For sorting and conflict detection.
    - `MWSE`: Morrowind Script Extender (dynamic mods, MCM).
    - `MGE XE`: Graphics and shaders ([MGE XE Readme.txt](MGE%20XE%20Readme.txt)).
    - `TES3Merge`: Merging leveled lists and records ([TES3Merge.ini](TES3Merge.ini)).
    - `tes3cmd`: Batch cleaning and multipatching.
- **Left-panel source**: [modlist_working.txt](modlist_working.txt) is the primary source of truth for left-panel mod order. [mo2_left_pane_priority_full.txt](mo2_left_pane_priority_full.txt) is **DEPRECATED** (severely out of sync, Feb 2026). See **Live Documents & Sync Discipline** below.

## Paths & Locations

- **Workspace base**: `C:\Games\Steam\steamapps\common\Morrowind`
- **Left-panel source**: [modlist_working.txt](modlist_working.txt) — primary source of truth for left panel. [mo2_left_pane_priority_full.txt](mo2_left_pane_priority_full.txt) is **DEPRECATED**.
- **MO2 modlist (left panel)**: `C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\modlist.txt` — generated from [modlist_working.txt](modlist_working.txt); do not hand-edit for order.
- **MO2 load order (right panel)**: `C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt` + same profile `Morrowind.ini` → `[Game Files]`. **Both must match** after every patch (see below).
- **Mod assets & readmes**:
    - `C:\Games\Morrowind mods\Mods`
    - `C:\Games\Morrowind mods\downloads`  
  Use these for readmes, file structure, COMPATIBILITY, REQUIREMENTS, CONFLICTS, NOTES, and LOAD ORDER. Pay attention to version history.

## Right Panel Load Order (Kado profile)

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

### TES3Merge / Merged Objects (Kado workflow)

**Scan readmes:** `python tools/scan_readme_merge_guidance.py` → [bs files/MERGE_README_SCAN_LATEST.txt](bs%20files/MERGE_README_SCAN_LATEST.txt). Archive: [bs files/archived_from_root/MERGE_RULES_FROM_READMES.txt](bs%20files/archived_from_root/MERGE_RULES_FROM_READMES.txt).

**Merge tail reference backup:** `loadorder.txt.2026_07_03_22_39_12` (profile folder).

#### Re-merge cheat sheet (MO2 closed for ini edits; merge from MO2 TES3Merge executable)

1. **Disable only** `Merged Objects.esp` (old output). Everything else stays enabled — Julan, VFWE fix, Secrets, Library are in `[FileFilters]` and skip merge automatically.
2. **Run TES3Merge**.
3. **Re-enable** `Merged Objects.esp`; confirm merge tail per `22_39_12` backup:
   - VFWE Definition Fixes → **Merged Objects.esp** → **VFWE_merged_objects_fix.ESP** → Secrets → Library → Julan tail → **Julan in the Crystal City.ESP** last.
4. **Create Backup** in MO2.

**Do not** disable source content mods (towns, quests, Wares, LGNPC, etc.) during the merge run.

#### `TES3Merge.ini` `[FileFilters]` (= false → enabled in MO2, excluded from merge)

| Group | Plugins | Why |
|-------|---------|-----|
| Body stack | Better Clothes Complete, Bodypart Race Fix, Better Bodies, Better Robes (+ TR), Mage Robes | Blank biped slots / BB skeleton |
| Creatures | `Creatures and Critters.ESP` | Author: no Merged Objects (script spawning) |
| LGNPC | `LGNPC_TelMora - OAAB_Tel Mora.esp` | natesse script |
| BTSH | `Beware the Sixth House - Dagoth Ur Voice Addon.esp` | Dagoth creature scripts (if enabled) |
| **Julan (all 15)** | `KS_Julan_Ashlander Companion_3.0_beta.esp` + all `Julan and …` / `Julan in …` patches through **Crystal City** | Companion scripts/NPC — load from source plugins in tethered order |
| Post-merge tail | `VFWE_merged_objects_fix.ESP`, Secrets, Library (Full + Dialogue Fix) | Must load **after** `Merged Objects.esp` |

Full list: repo [TES3Merge.ini](TES3Merge.ini) `[FileFilters]`.

Details: [bs files/BODYPART_SKELETON_NOTE.txt](bs%20files/BODYPART_SKELETON_NOTE.txt) §4, [bs files/MERGE_BEHAVIOR_NOTE.txt](bs%20files/MERGE_BEHAVIOR_NOTE.txt), [bs files/COMPANION_CHILDREN_PATCH_2026_07_03.txt](bs%20files/COMPANION_CHILDREN_PATCH_2026_07_03.txt).

#### `[ObjectFilters]` (NPC IDs excluded inside merge)

- `trebonius artorius`, `rp_vivec_jeweller` — VFWE keys; Definition Fix ESPs + `VFWE_merged_objects_fix` after merge.

#### LGNPC “merged dialogues” (TESTool) — N/A

TES3Merge does **not** merge DIALOG. LGNPC readme warnings about **Merged Dialogues.esp** do not apply. Only **LGNPC Tel Mora OAAB patch** is in `[FileFilters]` (script issue). Other LGNPC plugins merge normally.

#### Julan — all plugins in `[FileFilters]`

All 15 Julan ESPs are excluded from merge input. They stay **enabled**; records load from source plugins in tethered load order (companion_children cluster). No need to disable Julan during TES3Merge runs.

#### Readme scan — other notes (no ini change)

| Plugin | Readme says | Verdict |
|--------|-------------|---------|
| **Rise of House Telvanni.esm** | “Do not merge RoHT into a **compilation**” | **Skip** — mega-patch compilation, not TES3Merge; RoHT stays early ESM. |
| **BoV Stinkers modders resource** | optional ESP “should NOT be checked unless you want to merge” | **N/A** — optional ESP not in load order. |

Re-scan: `python tools/scan_readme_merge_guidance.py` → [bs files/MERGE_README_SCAN_LATEST.txt](bs%20files/MERGE_README_SCAN_LATEST.txt).

#### Must be **in** merge input (keep enabled during run)

Landmarks, OAAB Creature Loot, Tea Merchants, Wares, Booze, Shinies, Imperial Dwemer Society, Trays Itemized, Vintage Morrowind, Flora Glow + herbalism stack — readmes say run TES3Merge / merge lists+objects. See `MERGE_README_SCAN_LATEST.txt` → `MERGE_REQUIRED`.

#### MO2 drag note

`Merged Objects.esp` lives in **Overwrite** until you Create Mod from Overwrite. Merge tail order is authoritative on disk (`loadorder.txt`); use apply script + F5 if MO2 pane fights drags. **Never** put `VFWE_merged_objects_fix` above `Merged Objects`.


## Working Documents & MO2 Sync (CRITICAL)

- **modlist.txt** and **loadorder.txt** are MO2-owned files in the profile folder. **DO NOT overwrite them directly** — MO2 manages them and direct edits cause overwrite/restore conflicts.
- **Workflow**: Edit the "working" documents first. User converts modlist_working.txt → dated modlist backup file → restores in MO2 (Restore function) → saves in MO2 → MO2 writes a new modlist.txt. Same pattern for load order (load_order_tweaked_compact / working → dated loadorder backup → restore in MO2 → save).
- **modlist.txt** and **loadorder.txt** are **read-only** sources for the assistant — we read them to see current MO2 state, but never write to them.

## Modlist Display Order vs MO2 File Order (CRITICAL)

MO2's left panel and `modlist.txt` use **opposite line directions**. Getting this wrong breaks comparisons and restore exports.

### What the user sees in MO2 (display / read order)
- Read **top → bottom** in the MO2 left panel.
- **Top** = lower overwrite priority (loses file conflicts).
- **Bottom** = higher overwrite priority (**wins** file conflicts).
- Example body/clothes band (weak → strong as you read down): Better Robes → … → Better Clothes Complete → … → Robin's fixes → MissingHandsFix at the bottom.

### What MO2 writes to `modlist.txt` (file / save order)
- MO2 **saves in reverse** of display order.
- **Line 1** (top of file) = **bottom of MO2 panel** = **strongest** overwrite priority.
- **Last line** (bottom of file) = **top of MO2 panel** = **weakest** overwrite priority.
- Dated backups (`modlist.txt.YYYY_MM_DD_HH_MM_SS`) use the same reversed format.

### What [modlist_working.txt](modlist_working.txt) uses (human / assistant order)
- **Same as MO2 display**: top of file = top of MO2 panel (weak); bottom of file = bottom of MO2 panel (**wins**).
- Edit and reason about conflicts in this order — it matches how the user reads the list.
- **Do not** expect line-for-line position parity with `modlist.txt`; compare **mod sets** and **local sub-sequences** (e.g. robes → clothes → body stack), not raw file indices.

### Converting between working doc and MO2 file
| Direction | Action |
|-----------|--------|
| `modlist_working.txt` → MO2 restore backup | **Reverse** the `+`/`-` mod lines (keep section comment headers out of the export, or place them only in the working doc). |
| MO2 `modlist.txt` / dated save → audit working doc | **Reverse** enabled mod lines to get display order, then diff against `modlist_working.txt`. |
| Live MO2 truth | Profile `modlist.txt` or user-created dated save in `profiles\Kado\` — read-only for the assistant. |

### Load order (right panel) — not reversed
- `loadorder.txt` and [load_order_tweaked_compact.txt](load_order_tweaked_compact.txt) are **not** inverted: **earlier** = loads first, **later** = wins on records.
- Only the **left-panel modlist** uses the reverse-on-save rule.
- **Plugin binaries (`.esp`/`.esm`)**: never hand-build TES3 headers — copy an existing `tools/*_patch.py` template (e.g. `mmh_narsis_chest_patch.py`) and verify with `tes3cmd dump --head`.

## Modlist Sync Rules

- Keep [modlist_working.txt](modlist_working.txt) and **`profiles/Kado/modlist.txt`** synced (workspace [modlist.txt](modlist.txt) may mirror for editing; MO2 reads the profile copy).
- **Naming**: Keep Nexus mod titles accurate. Abbreviate only when the Nexus title itself abbreviates.
- **Brevity Rule**: [modlist_working.txt](modlist_working.txt) is the WORKING left-panel document. Keep it LEAN:
  - Include mod names exactly
  - Include subsection headers (describing block structure/dependencies)
  - Include ONLY brief inline comments (`# [category/note]`) for clarity
  - **DO NOT** accumulate detailed findings, compatibility matrices, or deep documentation
  - For detailed info: Use analysis files in `bs_files/` or dedicated live docs (nexus_id_database, mlox_user_suggested, load_order_tweaked_compact)
  - Example GOOD: `+Mod Name # [mlox: load BEFORE X]`  
  - Example BAD: `+Mod Name # [long explanation of all conflicts, patches, dependencies, test results...]`

## Essential Workflows

### 1. Adding/Updating Mods
- **Check Compatibility**: Consult [load_order_tweaked_compact.txt](load_order_tweaked_compact.txt) and [bs files/conflict_summary.txt](bs%20files/conflict_summary.txt).
- **Update Rules**: Add new rules to [mlox_user_suggested.txt](mlox_user_suggested.txt) using `mlox` syntax.
- **Document**: Add an entry to [load_order_tweaked_compact.txt](load_order_tweaked_compact.txt) with "Confidence", "Test checklist", and "Suggested PATCH" links.

### 2. Conflict Resolution
- **Hybrid Installs**: Follow established patterns like "Glowing Flames BEFORE ILFAS" to preserve mesh effects.
- **Patch Lifecycle**: Document missing patches in [missing_patches_ordered.txt](missing_patches_ordered.txt).
- **Validation**: After changes, check [Warnings.txt](Warnings.txt) and run `mlox` to verify sorting.

## Mod Info Sources & Nexus

- **Primary**: Consult `C:\Games\Morrowind mods\Mods` and `C:\Games\Morrowind mods\downloads` for readmes, file structure, COMPATIBILITY, REQUIREMENTS, CONFLICTS, NOTES, and LOAD ORDER. Pay attention to version history.
- **Fallback**: If no readme is found, use the Nexus website.
- **Finding Nexus when ID unknown**: Web-search the exact mod name; Nexus mods pages are usually among the first results (e.g. `site:nexusmods.com/morrowind` or plain search).
- **Nexus rate limit**: Wait **220–330 seconds** (random in range) between **every** Nexus request—no exceptions. Never hit Nexus without having waited since the last hit. One mod at a time: fetch one → update live docs for that mod → sleep → fetch next.
- **One at a time**: Google searches for Nexus IDs: one mod at a time. Nexus fetches: one mod at a time. Get all info (description, files contained up to optional) in one pass per mod.
- **Failure handling**: On first fetch failure (timeout, blocked, adult content)—skip, **still sleep 220–330s** before next attempt, add to retry list, do not prompt. On second try failure—notify the user and prompt them to paste the mod description (COMPATIBILITY, REQUIREMENTS, CONFLICTS, NOTES, LOAD ORDER).
- **Goal**: Fill the live documents (see below) with this info. Capture CONFLICTS, PATCHES, REQUIREMENTS, NOTES, RECOMMENDATIONS. Many mods already have partial info—add more as you find it.

## Live Documents & Sync Discipline

When adding or updating info, **search all** of these documents and keep them **in sync**. Update one only after considering the others.

### Comprehensive Mod Data Search Methodology

**When researching a mod or group of mods, follow this systematic approach:**

1. **Core Live Documents** (highest priority)
   - [nexus_id_database.txt](nexus_id_database.txt) — Nexus IDs, mod info dump, completion status
   - [mlox_user_suggested.txt](mlox_user_suggested.txt) — mlox rules (ORDER, REQUIRES, CONFLICTS, NOTES)
   - [load_order_tweaked_compact.txt](load_order_tweaked_compact.txt) — Plugin details, requirements, patches, ORDER advice
   - [missing_patches_ordered.txt](missing_patches_ordered.txt) — Tracking needed/missing patches
   - [modlist_working.txt](modlist_working.txt) — LEFT PANEL ONLY; keep brief (mod names + mini-comments)

2. **Analysis & Documentation Files** (custom .txt files in `bs_files/` and workspace root)
   - Search by mod type: `*BLOCK*ANALYSIS.txt`, `*COMPATIBILITY*.txt`, `*MOD_REFERENCE*.txt`
   - Search by location: `BALMORA*.txt`, `VIVEC*.txt`, `TELVANNI*.txt`, `ASHLANDS*.txt`, etc.
   - Search by feature: `QUEST*.txt`, `PATCH*.txt`, `ECOSYSTEM*.txt`
   - These files contain detailed findings, conflict chains, and deep dependencies NOT in modlist_working.txt

3. **Python & Automation Files** (diagnostic/analysis aids)
   - Search `.py` files for mod analysis: `analyze*.py`, `audit*.py`, `check*.py`
   - These may contain clues about mod relationships, redundancies, or validation rules

4. **Readmes and Metadata from Mods Data Folder** (direct source documentation)
   - Primary location: `C:\Games\Morrowind mods\Mods` — mod folders with readmes and file structure
   - Secondary location: `C:\Games\Morrowind mods\downloads` — archived download metadata
   - Content: Mod readmes, file structure, version history, COMPATIBILITY, REQUIREMENTS, CONFLICTS, NOTES, LOAD ORDER
   - These are direct from mod authors/packagers and take priority over analysis files

5. **Workspace Search Pattern** (when mod data location is unknown)
   - Use `grep_search` with mod keywords across entire workspace
   - Search for: mod name, Nexus ID, author name, feature keywords (e.g., "pilgrimage", "daedric", "lighthouse")
   - Example: Search for "Pilgrims in Peril", "55639", "pilgrimage quest", "sacred site" in parallel
   - Results will identify which analysis files contain detailed data on the mod

6. **Document Maintenance Rule**
   - **modlist_working.txt**: Brief only — mod names + 1-line inline comment (`# [category/note]`)
   - **Live Docs (nexus_id_database, mlox_user_suggested, load_order_tweaked_compact)**: Full details
   - **Analysis Files (bs_files/ and workspace)**: Deep findings, dependency chains, test results, recommendations
   - If information is too detailed for modlist_working.txt, it goes to analysis files

7. **Sync Example**
   - Discover Mod X has conflict with Mod Y
   - Record in: [mlox_user_suggested.txt](mlox_user_suggested.txt) (mlox CONFLICT rule)
   - Update: [load_order_tweaked_compact.txt](load_order_tweaked_compact.txt) (Mod X & Y entries) 
   - Document deep findings in: `bs_files/[RELEVANT_BLOCK]_ANALYSIS.txt`
   - Modlist_working.txt: Only mod names + minimal tags like `# [mlox: load before Y]`

**Goal**: Centralized, systematized documentation. modlist_working.txt stays clean and brief. All complex findings go to dedicated analysis files accessible via grep_search.

- **[nexus_id_database.txt](nexus_id_database.txt)**  
  Use the **bottom** as an info dump: which mods have sufficient info, which need more. **Consult every session** to see last progress and continue from there.

- **[mlox_user_suggested.txt](mlox_user_suggested.txt)**  
  Staging for mlox rules. Add CONFLICTS, PATCHES, NOTES, ORDERs. Use the **same syntax/format** as existing entries. Based on [mlox_base.txt](mlox_base.txt).

- **[missing_patches_ordered.txt](missing_patches_ordered.txt)** *(Right panel — plugins)*  
  Patches/mods we may need but do not have, or have but are tracking. Plugin-related.

- **[load_order_tweaked_compact.txt](load_order_tweaked_compact.txt)** *(Right panel — plugins)*  
  .esp plugin load order plus supporting info.

- **[load_order_tweaked.txt](load_order_tweaked.txt)** *(Right panel — plugins)*  
  One line per .esp; load order and brief info.

**Note format for mod info** (when filling from Nexus/readmes): Include both the **.esp name** and the **Nexus mod name** so we remember which file was chosen when a mod offers multiple options/patches. Format: `[.esp] from Nexus NNNNN ([Nexus page title]). [desc]`. For optional/patch ESPs from a larger mod: `[.esp] — optional file from Nexus NNNNN ([mod name]). [patch context]. [desc]`. Never delete existing correct data; only replace placeholders.

**Note**: The "Right panel" documents concern **plugin load order** (.esm/.esp). The left-panel / modlist docs concern **asset overwrite order**. These two sets do not need to match numerically.

## CRITICAL: Modlist.txt File Integrity & MO2 Auto-Rewriting

### The Problem

MO2 automatically **rewrites modlist.txt** whenever mod enabled/disabled status changes in the UI. This can corrupt the file in two ways:

1. **Prefix Reversion**: All mods prefixed with `-` (disabled) lose their load order grouping
2. **Auto-Alphabetization**: When MO2 encounters mods in its mod folder that aren't in its internal database, it:
   - Automatically generates a new modlist.txt in alphabetical order
   - Places unrecognized mods in an alphabetical section at the bottom
   - Separates them from the properly-sorted mods above

### Root Cause

MO2 maintains an **internal database of mod folders** (independent of modlist.txt). When you:
- Add new mods to the mods folder
- Create modlist.txt with those new mods listed
- Open MO2 without those mods being in MO2's internal registry

→ MO2 auto-rewrites modlist.txt, treating the unrecognized mods as "discovered but unknown", placing them alphabetically.

### The Solution: Source-of-Truth Architecture

**File Structure**:
- **[modlist_working.txt](modlist_working.txt)** ← **PRIMARY SOURCE OF TRUTH** (clean, no headers or annotations)
  - Contains ONLY: Header + 822 mod names (prefixed with +) in correct priority order
  - No section headers, no comments, no extra metadata
  - This is the canonical list; modlist.txt is GENERATED from this

- **[modlist.txt](modlist.txt)** ← **GENERATED OUTPUT** (regenerated from modlist_working.txt)
  - Contains: modlist_working.txt with mods reversed (MO2 reads top-to-bottom reversed) + DLC entries
  - MO2 consumes this file
  - Regenerated whenever needed using the PowerShell script below

### Regeneration Procedure (When modlist.txt Gets Corrupted)

**PowerShell Script** (always available in terminal):

```powershell
# Regenerate modlist.txt from modlist_working.txt
$workingPath = "c:\Games\Steam\steamapps\common\Morrowind\modlist_working.txt"
$molistPath = "C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\modlist.txt"

# Extract all mods from working file
$mods = @(Get-Content $workingPath | Where-Object { $_.Trim() -match '^\+' })

# Reverse for MO2 format
[array]::Reverse($mods)

# Build and write modlist.txt
$newContent = @()
$newContent += "# This file was automatically generated by Mod Organizer."
$newContent += $mods
$newContent += "*DLC: Bloodmoon"
$newContent += "*DLC: Tribunal"

$newContent | Set-Content -Path $molistPath -Encoding utf8

Write-Host "✓ Regenerated modlist.txt (822 mods)"
```

**When to Use**:
- If modlist.txt shows alphabetically-sorted mods (corruption detected)
- If new mods were added to modlist_working.txt and aren't appearing correctly in MO2
- If mods show as disabled (`-` prefix) when they should be enabled (`+`)
- Before major MO2 upgrades or profile changes

### Integrity Rules

1. **NEVER manually edit modlist.txt for load order** — regenerate it from modlist_working.txt instead
2. **Keep modlist_working.txt clean** — no section headers, no comments, JUST mod names
3. **Sync Discipline**: If you add/remove/reorder mods:
   - Edit [modlist_working.txt](modlist_working.txt) FIRST
   - Regenerate [modlist.txt](modlist.txt) from it
   - Open MO2 and verify all mods appear in correct order
4. **MO2 Manual Steps** (if modlist_working.txt sync'd but MO2 still shows corruption):
   - In MO2 left panel, **manually enable all mods** (Ctrl+A, right-click "Enable selected")
   - Close MO2 (saves new state to internal database)
   - Regenerate modlist.txt
   - Reopen MO2

### Historical Issue (Feb 2026)

**What Happened**: Added 12 new mods to modlist_working.txt. MO2 didn't recognize them in its internal database, so it auto-rewrote modlist.txt placing those 12 (and eventually ~700+ more) in alphabetical limbo at the bottom.

**Resolution**: 
1. Cleaned modlist_working.txt to remove all section headers (keeping ONLY `# header + mod names`)
2. User manually enabled all 822 mods in MO2's UI
3. Regenerated modlist.txt from clean modlist_working.txt
4. Subsequent reopenings of MO2 respected the load order

**Lesson**: Maintain modlist_working.txt as a clean, simple source file. Section headers and detailed comments belong in separate analysis files, not in the file MO2 depends on.

## Project Conventions

- **Links**: Always provide Nexus Mods or GitLab links for patches and requirements.
- **Naming**: Use official Nexus mod titles; abbreviate only when the Nexus title does (see **Modlist Sync Rules**).
- **Optimization**: Prefer "plugin-less" (mesh/texture only) replacers (not constrained by 255 ESP limit—using MGEXE UF—but pluginless mods are preferred; note: Wrye Bash BSA editing becomes tedious with 255+ mods anyway).
- **Shaders**: Reference `Rafael's PBR core` and `SPECULAR_MAP_INTERPRETATION` settings when discussing PBR/Specular textures.
- **Confidence Levels**: Mark mod compatibility as `High`, `Medium`, or `Low`.
- **Modlist Format**: [modlist.txt](modlist.txt) format is defined by MO2. Each mod must have its own line (no inline commas or multi-mod entries). Generated from [modlist_working.txt](modlist_working.txt).
- **Protected Documents**: Before making any changes to [mlox_user_suggested.txt](mlox_user_suggested.txt), [load_order_tweaked_compact.txt](load_order_tweaked_compact.txt), [missing_patches_ordered.txt](missing_patches_ordered.txt), or [modlist.txt](modlist.txt), prompt the user for confirmation and summarize the proposed changes.

## Key Files
- [Morrowind.ini](Morrowind.ini): Core engine config (managed carefully; `[Game Files]` synced by `apply_profile_loadorder.py`).
- [bs files/testing_and_progress.txt](bs%20files/testing_and_progress.txt): Current testing tasks and high-risk areas.
- [bs files/master morrowind modding testing.txt](bs%20files/master%20morrowind%20modding%20testing.txt): Playtest PRE-FLIGHT + location checklists.
- [bs files/master_mod_reference.txt](bs%20files/master_mod_reference.txt): Pointers to canonical master lists and scans.
- [docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md](docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md): Canonical Morrowind agent instructions (edit here; sync refreshes Copilot twin; Cursor rule is a thin pointer).
- [mlox_user_suggested.txt](mlox_user_suggested.txt): Staging for `mlox` rules.
- [load_order_tweaked_compact.txt](load_order_tweaked_compact.txt): Master plugin registry.
- [mo2_left_pane_priority_full.txt](mo2_left_pane_priority_full.txt): **DEPRECATED** (Feb 2026). Was: Left-panel source with Nexus IDs. Now superseded by modlist_working.txt.
- [modlist.txt](modlist.txt): MO2 left-panel list; consumed by MO2 from `profiles\Kado` (inverted for display). Generated from [modlist_working.txt](modlist_working.txt).
- [nexus_id_database.txt](nexus_id_database.txt): Nexus IDs and info-dump workspace for tracking mod info (see **Live Documents**).

---

## INTIMATE SECTION SORT WORKFLOW (Left Panel Optimization)

### Purpose
Systematically review and reorder [modlist_working.txt](modlist_working.txt) to achieve "ideal" install order status by analyzing each mod's compatibility, conflicts, requirements, recommendations, and correct overwrite precedence within its section.

### Critical Distinctions

**Left vs Right Panel (MO2 Architecture)**:
- **Left Panel** = Asset overwrite order (install order, file priority)
  - Determines which mod files "win" in conflicts
  - Bottom mod wins file conflicts (higher priority)
  - Manages dependencies: "Does Mod Y need Mod X's files to exist first?"
  - **modlist_working.txt** and **modlist.txt** represent this (left panel)

- **Right Panel** = Plugin load order (record override order)
  - Determines which plugins override game records
  - Later plugins override earlier ones
  - Managed in `profiles/Kado/loadorder.txt` + `Morrowind.ini` `[Game Files]`
  - **Patch via dated backups + `apply_profile_loadorder.py`** — see **Right Panel Load Order (Kado profile)**
  - **NOT being edited during left-panel-only phases** (Panel Scope Discipline)

**ESM vs ESP Handling**:
- **.esm files** (Elder Scrolls Master):
  - Auto-listed in installed mod, cannot be disabled without disabling entire mod
  - Automatically appear at TOP of right panel (load order)
  - ESMs can only sort within themselves on right panel
  - Do not manually reorder ESMs with ESPs

- **.esp files** (Elder Scrolls Plugin):
  - Optional within mod folders (selectable via "Optional ESPs" tab in MO2)
  - Only appear on right panel if explicitly enabled
  - ESPs always load AFTER ESMs on right panel
  - ESPs can only sort within themselves on right panel
  - Selected on left, sorted on right

### Working Documents

- **DO EDIT**: [modlist_working.txt](modlist_working.txt)
  - Active working document for sorting left panel
  - ONE mod at a time analysis and repositioning
  - Tracks all changes before final deployment

- **DO NOT EDIT**: [modlist.txt](modlist.txt) (in `C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado`)
  - This is what MO2 actually reads
  - Only overwrite once, explicitly, when user confirms final deployment

- **Reference (Do Not Edit)**: [message.txt](message.txt)
  - Randompal's canonical load order placement
  - Use to verify logical placement within and across sections
  - Shows expert placement philosophy

### Analysis Methodology (One Mod at a Time)

For each mod in modlist_working.txt:

1. **Gather Documentation**
   - Read README in `C:\Games\Morrowind mods\Mods\[mod_folder]\`
   - Consult [load_order_tweaked_compact.txt](load_order_tweaked_compact.txt) for plugin data
   - Check [nexus_id_database.txt](nexus_id_database.txt) for cached compatibility info
   - Review [mlox_base.txt](mlox_base.txt) and [mlox_user_suggested.txt](mlox_user_suggested.txt) for existing rules

2. **Check Cross-References**
   - **Compatibility**: Files edited, cells modified, assets used
   - **Conflicts**: Overlapping records, mesh/texture edits in same areas
   - **Requirements**: Dependencies (Tamriel_Data, OAAB_Data, specific masters)
   - **Recommendations**: Suggested placement relative to other mods
   - **Outside Block Issues**: Does this mod's location affect mods in other sections?

3. **Verify Placement Logic**
   - Is it in the right SECTION? (Location mods ≠ Quest mods, etc.)
   - Is it correctly ordered within the BLOCK? (Dependencies first)
   - Does it conflict with mods above/below it?
   - What does Randompal's [message.txt](message.txt) show for this mod?
   - Are there patches that indicate preferred load order?

4. **Document Findings**
   - Record in [intimate_section_sort_data_dump.txt](intimate_section_sort_data_dump.txt)
   - Reason for current placement
   - Any conflicts detected
   - Recommended action (stay/move/investigate further)

### Decision Process

**After full analysis of section**:
1. User reviews recommendation list with reasoning
2. User approves/rejects each move or provides alternatives
3. Agent implements approved changes atomically
4. Move to next section
5. Once all sections sorted, prepare for final [modlist.txt](modlist.txt) deployment

### Non-Alphabetical Check Rule

**Flag**: If any subsection appears alphabetically sorted, it is likely untouched and needs deep review. Alphabetical order is default/unreviewed state.

### Integrity Rules

- Never break dependency chains (mod that needs assets must load AFTER source assets)
- Never place quest mods before their required locations load
- Never override texture/mesh mods too early (preserve layering)
- Preserve Randompal's philosophy: Location mods→Region mods→Content mods→Patches
- Document all assumptions and deviations from Randompal
- If unsure about placement, note it and escalate to user
