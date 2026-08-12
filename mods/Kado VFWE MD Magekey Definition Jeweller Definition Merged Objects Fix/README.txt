Kado VFWE MD Magekey Definition Jeweller Definition Merged Objects Fix
========================================

Combines:
  - VFWE_MD_Magekey_Definition_Fix.ESP (or synthesized MISC)
  - VFWE_key_vivec_jeweller_Definition_Fix.ESP (or synthesized MISC)
  - VFWE_merged_objects_fix.ESP
  - rp_vivec_jeweller inventory graft from VFWE.esm

Record order: MISC → other → NPC_ (keys defined before inventories).
MISC NAME fields are null-terminated (fixes Item-not-found warnings).
Load AFTER Merged Objects.esp. Keep excluded from TES3Merge.
Also enable Kado VFWE Key Definitions.esm BEFORE VFWE.esm
(mod folder: Kado VFWE Key Definitions (before Merge)).
Disable the standalone definition-fix ESPs when using this.

Rebuild: python tools/kado_vfwe_combined_fix.py
Records: 20 (merged_fix source 17, md 0, jew misc 0, existing seed 20, jeweller graft True)
