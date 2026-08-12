Kado VFWE Key Definitions (before Merge)
========================================

Defines orphan VFWE keys so VFWE.esm does not warn at load:
  - _MD_MageKey
  - key_vivec_jeweller

MISC NAME fields are null-terminated (engine requires this).
Load BEFORE Vanilla friendly wearables expansion.esm (ESM block).
Keep the post-merge Kado VFWE … Merged Objects Fix.ESP after Merged Objects.

Rebuild: python tools/kado_vfwe_combined_fix.py
