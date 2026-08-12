Kado Suran Sload Duplicate Hide
===============================
MWSE-only.

Problem:
  Vanilla Friendly Wearables Expansion.esm AND Sload and Slavers.ESP both place
  the same three NPCs in Suran exterior at identical coordinates:
    mwc_slave_005  Adelaisa Cines  (skirt only)
    mwc_slave_006  Bili Tharyon    (skirt only)
    mwc_slaver_13  Dreyla Ves      (armored)

  Different FRMR indices → stacked duplicates. Same Hello lines; NPC defs
  are effectively identical (Sload does not add unique dialogue for them).

Fix: keep one ref per ID; disable extras.

Enable this mod. Leave VFW + Sload enabled.
