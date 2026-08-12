# MO2 Display Inversion Rules

**Canonical rules:** see [.cursorules](.cursorules) section *Modlist Display Order vs MO2 File Order*.

## Critical: MO2 display vs modlist.txt file

**MO2 saves `modlist.txt` in reverse of what you see in the left panel.**

| MO2 left panel (how you read it) | `modlist.txt` on disk |
|----------------------------------|------------------------|
| **Top** of panel | **Last** lines of file (weakest overwrite) |
| **Bottom** of panel (**wins** conflicts) | **Line 1** of file (strongest overwrite) |

### Editing workflow (do not edit live `modlist.txt` directly)
1. Edit **[modlist_working.txt](modlist_working.txt)** in **display order** (top = weak, bottom = wins).
2. **Reverse** the `+`/`-` mod lines to produce a dated MO2 restore backup.
3. Restore in MO2 → save → MO2 writes `modlist.txt` (reversed again).

### Comparing MO2 to working doc
- **Mod names**: compare enabled sets (handle `+`/`-` lines in MO2 file).
- **Order**: reverse MO2 file order first, then diff against `modlist_working.txt`.
- **Do not** expect identical line numbers between the two files.

### Kado patch `.esp` files (header format)

Same discipline as modlist reversal: **do not invent binary layout.**

- Regenerate from [tools/mmh_narsis_chest_patch.py](tools/mmh_narsis_chest_patch.py), [tools/galdalior_mc_patch.py](tools/galdalior_mc_patch.py), or [tools/caldera_helvi_chest_patch.py](tools/caldera_helvi_chest_patch.py).
- Verify: `tes3cmd dump --head patch.esp` (Version 1.3, clean masters).
- Details: [docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md](docs/KADO_MORROWIND_AGENT_INSTRUCTIONS.md) § **Kado Patch ESP Format**.

### Profile path (read-only for tooling)
`C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\modlist.txt`

### File Management:
- `modlist.txt` = Primary load order file (inverted for MO2's display logic)
- `modlist.bak` = Auto-backup created by MO2
- `lockedorder.txt` = Updated when MO2 closes (related to locked order state)
- Close MO2 before making direct edits to avoid conflicts

---

## Why MO2 Keeps Rewriting modlist.txt (Non‑CAPS Separators Come Back)

**What’s going on:** MO2 **overwrites** `modlist.txt` when it exits. It writes whatever is in its in‑memory mod list. Edits you make to `modlist.txt` externally are lost as soon as MO2 saves on close.

**Why the 15 non‑CAPS categories keep reappearing:** Those categories are **separator folders** in the Mods directory, not just lines in `modlist.txt`:

- **MO2 Mods path:** `C:\Games\Morrowind mods\Mods`
- MO2 scans that folder and treats **every** subfolder as a mod (or separator).
- The 15 “to delete” separators exist as real folders, e.g.:
  - `Visuals_separator`, `User Interface_separator`, `Sound_separator`,
  - `Quests Guilds Factions_separator`, `Places_separator`, `Model Retextures_separator`,
  - `Meshes_separator`, `Lighting_separator`, `Items_separator`, `Gameplay_separator`,
  - `Fixes_separator`, `Extras_separator`, `Experimental_separator`,
  - `Dependencies, Resources, & New Lands_separator`, `Core Files_separator`

So MO2 **always** finds them when it loads, adds them to the list, and writes them back into `modlist.txt` on exit. Editing `modlist.txt` alone doesn’t fix it.

**Fix (permanent):**

1. **Fully close MO2** (no tray, no processes).
2. **Move** those 15 separator **folders** out of `C:\Games\Morrowind mods\Mods` so MO2 no longer sees them.
   - Use the script: `move_separator_folders_out_of_mods.py` (run from the Morrowind workspace folder).
   - It moves them to `SeparatorsRemovedBackup` under the Morrowind install. You can change that path in the script if you prefer.
3. **Clean modlist.txt** of the 15 separator **lines**: run `remove_non_caps_separators.py` (it edits the Kado profile `modlist.txt`).
4. **Reopen MO2.** It will load the cleaned list, not see those folders, and won’t re‑add them. On exit, it will save a `modlist.txt` without them.

**There is no MO2 setting to “stop overwriting modlist.”** MO2 always saves its current mod list on exit. The only way to keep the 15 gone is to remove them from the Mods folder (and optionally clean `modlist.txt` as above) so they’re no longer part of MO2’s list.

