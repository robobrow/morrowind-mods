Kado Bardic Entertainers Interop
==========================================================

GLOBAL for innkeepers/publicans (not Bacola-only anymore).

Topic: stage a performance
  Choice 200  Bardic lute
  Choice 201  Entertainers variety (dance/juggle/jokes...)
  Choice 202  Never mind

MWSE hides 'give a performance' and 'entertain the patrons' until you
pick a path for that NPC (prevents global Choice loops). Route clears
when you talk to a different NPC.

infoFilter / activate / infoGetText only run for the three performance
topics (or our fork INFO ids). Performance topics are hidden and blocked
for non-innkeepers AND during CharGen (Gravius) — the ESP fork has no
class filter, so a CharGen skip previously softlocked dialogue on Choice.

Does not edit Bardic/EE INFO ids, journals, or Choice 1-90.

Left: below Bardic Inspiration (+ Entertainers Expanded).
Right: AFTER BardicInspiration.esp (and EE).
Requires MWSE (ships MWSE/mods/kado/bardicEntertainersInterop).

Regenerate: python tools/kado_bardic_entertainers_interop.py
