# morrowind-mods

Katie Kinkel’s Morrowind modding workspace: load-order docs, Python patch tools, and **Kado** compatibility patches.

**GitHub:** https://github.com/robobrow/morrowind-mods

## Layout

| Path | Contents |
|------|----------|
| `tools/` | Load-order / ESP / patch scripts (reproducible tooling) |
| `mods/` | Kado-authored MO2 patch mods (sources; large binaries ignored) |
| `bs_files/` | Analysis notes and profile snapshots |
| `docs/` | Project docs |
| `modlist_working.txt` | Working modlist |
| `TES3Merge.ini`, `MO2_DISPLAY_RULES.md`, etc. | Config / rules |

Vanilla game data, vendor binaries, and large textures/meshes are **not** tracked. Reinstall those from Steam / Nexus as needed; regenerate patches with `tools/`.

FF7 autobattle work moved to: https://github.com/robobrow/ff7-pc-autobattle-mod
