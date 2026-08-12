from pathlib import Path
plugins = [l.strip() for l in Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
idx = {p.lower(): i + 1 for i, p in enumerate(plugins)}
rules = [
    ("OAAB_Data before OAAB_Saplings esm", "OAAB_Data.esm", "OAAB_Saplings.esm"),
    ("OAAB_Data before Shipwrecks esm", "OAAB_Data.esm", "OAAB - Shipwrecks.esm"),
    ("OAAB_Data before Tombs esm", "OAAB_Data.esm", "OAAB - Tombs and Towers.esm"),
    ("Wares OAAB after Wares base", "Wares-base.esm", "Wares_lists_OAAB.ESP"),
    ("Caldera OAAB after DD Caldera", "DD_Caldera_Expansion.esp", "OAAB Better Caldera Interiors.ESP"),
    ("Seawall before saplings patch", "Great Seawall of Vivec.ESP", "OAAB_Saplings Great Seawall of Vivec patch.esp"),
    ("LDM before BJTL", "LDM - Context Matters 1.7.ESP", "OAAB Brother Junipers Twin Lamps.esp"),
    ("BJTL before MEC patch", "OAAB Brother Junipers Twin Lamps.esp", "OAAB Twin Lamps - MW Extended Cut patch.ESP"),
    ("MEC before TL-MEC patch", "Morrowind Extended Cut.esp", "OAAB Twin Lamps - MW Extended Cut patch.ESP"),
    ("BJTL before script fix", "OAAB Brother Junipers Twin Lamps.esp", "OAAB Brother Junipers Twin Lamps - Script Fix.esp"),
    ("BJTL before Camonna patch", "OAAB Brother Junipers Twin Lamps.esp", "OAAB Brother Junipers Twin Lamps - Camonna Tong Compatibility Patch.esp"),
    ("Shipwrecks esm before TR patch", "OAAB - Shipwrecks.esm", "OAAB - Shipwrecks - TR Patch.ESP"),
    ("Shipwrecks esm before SGOTN patch", "OAAB - Shipwrecks.esm", "Ashfront Sheogorad - OAAB Shipwrecks Patch.esp"),
    ("OAAB Tel Mora before LGNPC TelMora", "OAAB_Tel Mora.ESP", "LGNPC_TelMora.esp"),
    ("LGNPC TelMora before UL OAAB patch", "LGNPC_TelMora.esp", "UL_-_OAAB_Tel_Mora_Patch.esp"),
    ("UL before UL OAAB patch", "Uvirith's Legacy_3.53.esp", "UL_-_OAAB_Tel_Mora_Patch.esp"),
    ("LGNPC TelMora before merge patch", "LGNPC_TelMora.esp", "LGNPC_TelMora - OAAB_Tel Mora.esp"),
    ("VFWE esm before cephalopod", "Vanilla friendly wearables expansion.esm", "OAAB_cephalopod armor patch.ESP"),
    ("Saplings esm before remover", "OAAB_Saplings.esm", "OAAB_Saplings_Remover AI.esp"),
    ("Minor plantations before saplings patch", "MinorPlantationsRedone.esp", "OAAB_Saplings Minor Plantations Redone patch.esp"),
    ("BJTL before saplings BJTL patch", "OAAB Brother Junipers Twin Lamps.esp", "OAAB_Saplings BrotherJunipersTwinLamps patch.esp"),
    ("Concept plantations before saplings patch", "Concept_Arts_plantations.esp", "OAAB_Saplings Concept Arts plantations patch.esp"),
]
for label, a, b in rules:
    ai, bi = idx.get(a.lower()), idx.get(b.lower())
    if ai is None or bi is None:
        print(f"MISSING [{label}]")
    elif ai < bi:
        print(f"OK   [{label}] #{ai} -> #{bi}")
    else:
        print(f"FAIL [{label}] {a} (#{ai}) before {b} (#{bi})")
