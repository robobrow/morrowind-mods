Kado CharGen Guard
==================

2026-08-04 update (Spacebar hard-freeze):
  Buying Game VFS was confirmed loaded; freeze still happened on Activate.
  Added:
  - UI Expansion MenuDialog CharGen/Gravius skip
  - SmoothTalker Space combat-talk hardened (Space == Activate race)
  - DIAG tracers: look for "[Kado CharGen Guard DIAG]" in MWSE.log

VFS overrides (this mod must win on left panel):
  talkingMatters/main.lua
  SmoothTalker/main.lua + vanillaDialog.lua
  buyingGame/main.lua
  Virnetch/.../services/services.lua
  UI Expansion/MenuDialog.lua
  kado/chargenGuardDiag/main.lua   (logging only)

If Gravius still hard-freezes (music only), check MWSE.log last DIAG line:
  ACTIVATE only, no MenuDialog OPEN → hung before/during native menu build
  MenuDialog OPEN then silence → hung in a MenuDialog uiActivated hook
  infoResponse NIL spam → still a nil-command handler somewhere

A/B if still broken (one change per run):
  1. Disable UI Expansion only
  2. Disable SmoothTalker + Talking Matters + CharGen Guard together
  3. Disable Buying Game only
