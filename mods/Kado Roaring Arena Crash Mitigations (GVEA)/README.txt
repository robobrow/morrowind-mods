Kado Roaring Arena Crash Mitigations
====================================

One MO2 mod combining three prior pieces:

1) Bustling Vivec.ESP (overwrite)
   - tes3cmd-deleted CELL "vivec, arena (4, -11)" only
   - Upstream Bustling folder stays untouched; this mod must win the
     Bustling Vivec.ESP file conflict (left panel below Bustling Vivec)

2) MWSE GVEA_DisableSpectate
   - Forces GVEA_DisableSpectate = 1 (fewer Roaring spectators)

3) MWSE Roaring Arena Crash Fix
   - Cleanup on leaving Arena mid-fight + between-rounds cleanup

REQUIREMENTS
- Bustling Vivec (enabled)
- Roaring Arena - Betting and Bloodletting (enabled)
- MWSE 2.1+

LEFT PANEL
- Below Bustling Vivec (ESP overwrite)
- Below Roaring Arena - Betting and Bloodletting
- Disable: Roaring Arena - Fewer Spectators (Crash Fix)
- Disable: Roaring Arena - Crash Fix

RIGHT PANEL
- No new plugins. Bustling Vivec.ESP is the same filename as upstream.

REBUILD ESP (if Bustling updates)
  Copy Bustling Vivec.ESP into this mod folder, then from Morrowind root:
  tes3cmd delete --type cell --match "vivec, arena \(4, -11\)" --backup-dir "bs files/tes3cmd_backups" "C:\Games\Morrowind mods\Mods\Kado Roaring Arena Crash Mitigations\Bustling Vivec.ESP"
  Remove any Bustling Vivec~1.ESP leftover from the mod folder.
