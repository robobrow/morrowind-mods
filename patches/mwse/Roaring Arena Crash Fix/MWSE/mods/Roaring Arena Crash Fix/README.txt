Roaring Arena Crash Fix
=======================

MWSE Lua mod that fixes crashes when leaving Vivec Arena mid-fight (e.g. teleporting to Balmora).

REQUIREMENTS
- Morrowind + Tribunal + Bloodmoon
- MWSE (Morrowind Script Extender) 2.1+
- Roaring Arena - Betting and Bloodletting (Nexus 50954)
- Load after Roaring Arena (MWSE mods load independently; no load order conflict)

WHAT IT FIXES
1. Creature cleanup on leave: When you teleport/leave the Arena during a fight,
   GVEA creatures were not cleaned up. Their refs persisted with invalid scene
   graphs, causing NiNode crashes when loading another cell.

2. Stuck fights between rounds: Dead fighter and winner not leaving; new fighter
   appears while the old one remains. Fix: 10 seconds after an Arena combatant
   death, cleanup runs to remove dead refs and the winner.

3. Spectator refs: Disables GVEA spectator NPCs when leaving the Arena to prevent
   "No scene graph found" animation errors during cell unload.

HOW IT WORKS
- On cell leave (cellChanged): Sets GVEA_ForceClean, deletes creatures, disables
  spectators. Prevents teleport crash.
- On death (death event): When a GVEA_T1/T2 combatant dies in Arena, schedules
  a 10-second (game time) timer. When it fires: removes dead refs; if only one
  living combatant remains (winner), sets ForceClean and removes them too.
- Creatures respawn from leveled lists on next fight; spectators reload when you return.

INSTALLATION
Install via Mod Organizer 2: add as a new mod from archive, or copy this folder
into C:\Games\Morrowind mods\Mods\. MO2 will virtualize to Data Files\MWSE\mods\.

To zip for reinstall: zip the "Roaring Arena Crash Fix" folder (which contains
Data Files\...) so the archive has the correct structure when extracted.

UNINSTALL
Disable or remove from Mod Organizer 2.

CREDITS
- Roaring Arena by GrumblingVomit, Von Djangos (Nexus 50954)
- Community patch - no affiliation with original authors
