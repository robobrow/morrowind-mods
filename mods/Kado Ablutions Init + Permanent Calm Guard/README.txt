Kado Ablutions Hygiene Calm Fix
================================

Fixes MWSE issues without editing the upstream mod folders on disk
(VFS overrides from this mod, which must sit below the parents):

1. Hygiene HUD Bars vs Vvardenfell Ablutions race
   Hygiene can read player.data.VvardenfellAblutions before Ablutions
   creates it (MenuMulti often fires before "loaded").
   - This mod pre-inits that table (loaded / MenuMulti / cellChanged).
   - VFS override of TribalLu/HygieneBar/main.lua nil-guards fillbar
     updates so a missed pre-init cannot error.

2. Permanent Calm - Pacifist Option nil caster spam
   When Calm ends with no caster, stock main.lua errors on e.caster.mobile.
   VFS override of biltjan/illusion/calm/main.lua adds a nil guard.

Left panel: below Permanent Calm, Hygiene HUD Bars, and Ablutions (Storm edit).
No ESP. Enable this mod in MO2.
