Kado Bathhouse Clean (No Dirty Cells)
=====================================

Cleaned drop-in for Balmora Bathhouse 1.03.esp.

WHY drop "other settlement" CELLs?
----------------------------------
Audited Balmora Bathhouse 1.03.esp ref-by-ref (2026-07-20). Those cells are
NOT alternate-town bathhouse exteriors compatible with Suran/Khuul/etc. mods.

  Dagon Fel / Suran / Khuul exteriors          → 0 refs (empty dirty headers)
  West Gash (-3,-1), BC (-5,-2), Balmora (-3,-3) → 0 refs
  Ald-ruhn / Vivec / Caldera / most MH / Sotha  → 0 refs
  Mournhold, Sadri Manor                        → 1 dirty vanilla wall touch only
  Balmora (-2,-2)                               → 5 vanilla flora moves (Lucewind clash risk)

Empty CELL last-writes can still stomp other settlement mods' cell ownership
for no gameplay benefit. Safe to drop.

KEEPS (real content)
--------------------
  Balmora, Bath House + bath house,* interiors
  Grazelands Estate, Bath and Sauna
  Balmora (-3,-2) exterior — entrance door + local architecture (Lucewind clash;
    kept so the door works; trim further later if needed)
  All object / NPC / dialogue records (Baltol, etc.)

SETUP
-----
  Left: enable this mod BELOW Bathhouse - Revisited.
  Optional ESPs on Bathhouse - Revisited: UNCHECK Balmora Bathhouse 1.03.esp
  Enable Kado Bathhouse Clean (No Dirty Cells).ESP instead.
  Do NOT load both.

  Then enable Kado Bathhouse Lucewind Exterior Fix AFTER this Clean ESP.
  Exterior Fix masters Clean (not stock 1.03) — stock can stay unchecked.

Regenerate: python tools/kado_bathhouse_clean_cells.py
