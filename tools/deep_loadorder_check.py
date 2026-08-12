"""
Phase 2: Deep load order analysis
- Check active conflicts from mlox rules
- Fuzzy match for LGNPC_NoLore and similar variant names
- Scan for LGNPC ordering violations
- Check mod readmes for load order guidance
- Verify all REQUIRES dependencies are met
- Identify plugins that appear to be groundcover (should NOT be in active load order)
"""
import re
import os

MO2_LOADORDER = r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt"

def read_loadorder():
    plugins = []
    with open(MO2_LOADORDER, 'r', encoding='utf-8-sig') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                plugins.append(line)
    return plugins

def main():
    plugins = read_loadorder()
    plugins_lower = {p.lower(): (i+1, p) for i, p in enumerate(plugins)}
    
    print(f"=== DEEP LOAD ORDER ANALYSIS ===")
    print(f"Total plugins: {len(plugins)}\n")
    
    # =====================================================
    # 1. ACTIVE CONFLICT CHECKS
    # =====================================================
    print("=" * 70)
    print("1. ACTIVE CONFLICT CHECKS (from mlox_base)")
    print("=" * 70)
    
    conflict_groups = [
        ("Entertainers versions", [
            "entertainers.esp", "Entertainers Expanded.esp", "CleanEntertainers.esp"
        ]),
        ("LeFemm Armor versions", [
            "LeFemmArmor.esp"
        ]),
        ("Master Index versions", [
            "master_index.esp", "Master Index Naturalized.esp", "MasterIndexRedux.esp",
            "CleanMasterIndex.esp", "MasterIndex.esp"
        ]),
        ("Area Effect Arrows versions", [
            "AreaEffectArrows.esp", "AreaEffectArrows XB Edition.esp",
            "Area Effect Arrows.esp", "Area Effect Projectiles.esp",
            "Area Effect Projectiles (PAR Edit).esp", "CleanAreaEffectArrows.esp"
        ]),
        ("Building Up Uvirith's (Grave vs Legacy)", [
            "Building Up Uvirith's Grave 1.1.esp", "Building Up Uvirith's Legacy1.1.ESP"
        ]),
        ("Dubdilla mods", [
            "Dubdilla Location Fix.ESP", "Dubdilla Overhaul.ESP"
        ]),
        ("The Tribe Unmourned versions", [
            "The Tribe Unmourned (GHD).esp", "The Tribe Unmourned.esp"
        ]),
        ("Thirsk Expanded versions", [
            "Thirsk Expanded.esp", "Thirsk Expanded Family.esp"
        ]),
        ("LGNPC Seyda Neen versions", [
            "LGNPC_SeydaNeen_OM.esp", "LGNPC_SeydaNeen_Lt.esp",
            "Lgnpc_SN.esp", "LGNPC_SeydaNeen.esp", "LGNPC Gowns.esp"
        ]),
        ("LGNPC Suran versions", [
            "LGNPC_Suran.esp", "LGNPC_Suran_Lt.esp"
        ]),
        ("LGNPC Ebonheart versions", [
            "LGNPC_Ebonheart.esp", "LGNPC_Ebonheart_Lt.esp"
        ]),
        ("Merged list plugins (use TES3Merge instead)", [
            "Merged Objects.esp", "multipatch.esp", "Mashed Lists.esp"
        ]),
        ("Dark Brotherhood delay mods", [
            "Expansion Delay.esp", "DB_Attack_Mod.esp", "ddb.esp",
            "Murderous Dreams.esp"
        ]),
        ("CharGen mods", [
            "altbegin.esp", "Quick Char.esp", "QuickChar.esp",
            "Immersive Chargen.esp", "CharGen_Revamped_v14.esp",
            "PrivateersHold.esp", "SilentCharGen.esp"
        ]),
        ("Uvirith's Legacy vs RF Furniture (door inaccessible)", [
            # Not a true conflict group - just noting both are present
        ]),
        ("WhiteSuran2 versions", [
            "WhiteSuran2.esp", "WhiteSuran2_MD_Edition.esp"
        ]),
    ]
    
    for name, group in conflict_groups:
        found = []
        for esp in group:
            if esp.lower() in plugins_lower:
                pos, real_name = plugins_lower[esp.lower()]
                found.append(f"{real_name} (pos {pos})")
        if len(found) > 1:
            print(f"\n  ⚠ CONFLICT: {name}")
            for f in found:
                print(f"    Active: {f}")
        elif len(found) == 1:
            print(f"\n  ✓ OK: {name} - only {found[0]} active")
        else:
            print(f"\n  - NONE ACTIVE: {name}")
    
    # Special check: Uvirith's Legacy + RF Furniture
    ul_found = None
    rf_found = None
    for p_lower, (pos, real) in plugins_lower.items():
        if "uvirith" in p_lower and "legacy" in p_lower and p_lower.endswith('.esp'):
            ul_found = (pos, real)
        if p_lower == "rf - furniture shop.esm":
            rf_found = (pos, real)
    if ul_found and rf_found:
        print(f"\n  ⚠ POTENTIAL ISSUE: Uvirith's Legacy + RF Furniture Shop")
        print(f"    {ul_found[1]} (pos {ul_found[0]}) and {rf_found[1]} (pos {rf_found[0]})")
        print(f"    mlox warns: RF shop door in St. Delyn's Waistworks becomes inaccessible with UL loaded")
    
    # =====================================================
    # 2. LGNPC ORDERING ANALYSIS (CRITICAL)
    # =====================================================
    print("\n\n" + "=" * 70)
    print("2. LGNPC PLUGIN ORDERING ANALYSIS")
    print("=" * 70)
    
    # Find all LGNPC plugins
    lgnpc_plugins = []
    for p_lower, (pos, real) in sorted(plugins_lower.items(), key=lambda x: x[1][0]):
        if 'lgnpc' in p_lower:
            lgnpc_plugins.append((pos, real))
    
    print(f"\nAll LGNPC plugins ({len(lgnpc_plugins)}):")
    for pos, name in lgnpc_plugins:
        print(f"  {pos:4d}. {name}")
    
    # Check: NoLore should be BEFORE all location LGNPC mods
    nolore_plugins = [(pos, name) for pos, name in lgnpc_plugins if 'nolore' in name.lower()]
    location_lgnpc = [(pos, name) for pos, name in lgnpc_plugins 
                       if 'nolore' not in name.lower() 
                       and 'patch' not in name.lower()
                       and 'script fix' not in name.lower()
                       and 'dialogue' not in name.lower()]
    
    if nolore_plugins:
        print(f"\n  NoLore plugin(s):")
        for pos, name in nolore_plugins:
            print(f"    {pos:4d}. {name}")
        print(f"\n  LGNPC location mods (should all be AFTER NoLore):")
        for pos, name in location_lgnpc:
            print(f"    {pos:4d}. {name}")
        
        for npos, nname in nolore_plugins:
            violations = [(pos, name) for pos, name in location_lgnpc if pos < npos]
            if violations:
                print(f"\n  ⚠ VIOLATION: {nname} (pos {npos}) loads AFTER these location mods (should be before):")
                for pos, name in violations:
                    print(f"    {pos:4d}. {name}")
    
    # Check LGNPC internal ordering (mlox rules):
    # TelUvirith -> PaxRedoran
    # IndarysManor -> PaxRedoran  
    # PaxRedoran -> SoulSicknessPatch
    print(f"\n  LGNPC internal ordering checks (mlox rules):")
    
    lgnpc_positions = {}
    for pos, name in lgnpc_plugins:
        key = name.lower()
        lgnpc_positions[key] = pos
    
    order_checks = [
        ("LGNPC_TelUvirith.esp", "LGNPC_PaxRedoran.esp"),
        ("LGNPC_IndarysManor.esp", "LGNPC_PaxRedoran.esp"),
        ("LGNPC_PaxRedoran.esp", "LGNPC_SoulSicknessPatch_v1_00.esp"),
    ]
    
    for first, second in order_checks:
        pos_a = lgnpc_positions.get(first.lower())
        pos_b = lgnpc_positions.get(second.lower())
        if pos_a and pos_b:
            status = "✓ OK" if pos_a < pos_b else "⚠ VIOLATION"
            print(f"    {status}: {first} (pos {pos_a}) {'<' if pos_a < pos_b else '>'} {second} (pos {pos_b})")
        else:
            missing = first if not pos_a else second
            print(f"    ? MISSING: {missing}")
    
    # =====================================================
    # 3. REQUIRES DEPENDENCY CHECKS
    # =====================================================
    print("\n\n" + "=" * 70)
    print("3. REQUIRES DEPENDENCY CHECKS")
    print("=" * 70)
    
    requires_checks = [
        ("RF - Bethesda Furniture.esp", "RF - Furniture shop.esm"),
        ("WhiteSuran2_patch_vurt.esp", "WhiteSuran2_MD_Edition.esp"),
        ("WhiteSuran2_PPOF_Patch.esp", "WhiteSuran2_MD_Edition.esp"),
        ("Thirsk Expanded Family.esp", "MW_Children_1_0.esm"),
        ("Thirsk Expanded.esp", "Bloodmoon.esm"),  
        ("Suran Extended Family.esp", "MW_Children_1_0.esm"),
        ("Tales of Tel Branora.esp", "LeFemmArmor.esp"),
        ("TeaMod_TeaGiving.esp", None),  # needs TeaMod_*.esp
        ("TR_Mainland.esm", "Tamriel_Data.esm"),
    ]
    
    for plugin, required in requires_checks:
        plugin_present = plugin.lower() in plugins_lower
        if required:
            req_present = required.lower() in plugins_lower
            if plugin_present:
                if req_present:
                    print(f"  ✓ {plugin} -> {required} (both present)")
                else:
                    print(f"  ⚠ MISSING DEP: {plugin} (present) needs {required} (NOT FOUND)")
            else:
                print(f"  - {plugin} not active (no check needed)")
        else:
            # Special: TeaMod needs TeaMod_*.esp  
            if plugin_present:
                teamods = [name for p_lower, (pos, name) in plugins_lower.items() 
                           if 'teamod' in p_lower and p_lower != plugin.lower()]
                if teamods:
                    print(f"  ✓ {plugin} -> TeaMod base ({', '.join(teamods)} present)")
                else:
                    print(f"  ⚠ MISSING DEP: {plugin} needs TeaMod base ESP (NOT FOUND)")
    
    # =====================================================
    # 4. GROUNDCOVER PLUGINS CHECK (should NOT be enabled)
    # =====================================================
    print("\n\n" + "=" * 70)
    print("4. GROUNDCOVER PLUGINS CHECK (should NOT be in active load order)")
    print("=" * 70)
    
    groundcover_patterns = [
        r'grass', r'rem_', r'aesgr', r'aesadgr', r'groundcover',
        r'vurt\'s groundcover', r'vurt\'s corals', r'sgotn_',
        r'vsw-rem', r'gotn_grass', r'kn_rem', r'lush_synthesis'
    ]
    
    ground_found = []
    for p_lower, (pos, real) in sorted(plugins_lower.items(), key=lambda x: x[1][0]):
        for pattern in groundcover_patterns:
            if re.search(pattern, p_lower):
                ground_found.append((pos, real))
                break
    
    if ground_found:
        print(f"\n  Found {len(ground_found)} potential groundcover plugins in active load order:")
        for pos, name in ground_found:
            print(f"    {pos:4d}. {name}")
        print(f"\n  These should ONLY be used in MGE XE distant land generation, not enabled!")
    else:
        print(f"\n  ✓ No groundcover plugins found in active load order")
    
    # =====================================================
    # 5. PLUGIN POSITION ANOMALIES
    # =====================================================
    print("\n\n" + "=" * 70)
    print("5. PLUGIN POSITION ANOMALIES")
    print("=" * 70)
    
    # Check: All .esm files should be at the top
    esm_plugins = [(pos, name) for p_lower, (pos, name) in plugins_lower.items() if p_lower.endswith('.esm')]
    esp_plugins = [(pos, name) for p_lower, (pos, name) in plugins_lower.items() if p_lower.endswith('.esp')]
    
    if esm_plugins and esp_plugins:
        max_esm_pos = max(pos for pos, _ in esm_plugins)
        min_esp_pos = min(pos for pos, _ in esp_plugins)
        
        print(f"\n  ESMs: {len(esm_plugins)} plugins (positions 1-{max_esm_pos})")
        print(f"  ESPs: {len(esp_plugins)} plugins (positions {min_esp_pos}-{max(pos for pos, _ in esp_plugins)})")
        
        if max_esm_pos >= min_esp_pos:
            print(f"\n  ⚠ INTERLEAVING: ESM at position {max_esm_pos} is after ESP at position {min_esp_pos}")
            # Find ESMs that are after the first ESP
            late_esms = [(pos, name) for pos, name in esm_plugins if pos >= min_esp_pos]
            if late_esms:
                print(f"  Late ESMs:")
                for pos, name in sorted(late_esms):
                    print(f"    {pos:4d}. {name}")
        else:
            print(f"\n  ✓ All ESMs load before all ESPs")
    
    # Check: Merged Objects.esp should be very late
    if "merged objects.esp" in plugins_lower:
        mo_pos, mo_name = plugins_lower["merged objects.esp"]
        total = len(plugins)
        if mo_pos < total * 0.9:
            print(f"\n  ⚠ Merged Objects.esp at position {mo_pos}/{total} - should be near the end")
        else:
            print(f"\n  ✓ Merged Objects.esp at position {mo_pos}/{total} - near the end")
    
    # =====================================================
    # 6. EXPANSION DELAY CHECK
    # =====================================================
    print("\n\n" + "=" * 70)
    print("6. EXPANSION DELAY POSITION CHECK")
    print("=" * 70)
    
    if "expansion delay.esp" in plugins_lower:
        ed_pos, ed_name = plugins_lower["expansion delay.esp"]
        print(f"  Expansion Delay.esp at position {ed_pos}")
        # Should load very early (after ESMs, before most content)
        if ed_pos < 50:
            print(f"  ✓ Early position - good for DB attack delay")
        else:
            print(f"  ℹ Position {ed_pos} - typically loads early but depends on setup")
    
    # =====================================================
    # 7. PATCH PLUGINS POSITION CHECK
    # =====================================================
    print("\n\n" + "=" * 70)
    print("7. PATCH PLUGINS - LOAD AFTER THEIR PARENTS")
    print("=" * 70)
    
    # Common patterns: patches should load after their parent mods
    patch_parent_checks = []
    for p_lower, (pos, real) in plugins_lower.items():
        if 'patch' in p_lower or 'script fix' in p_lower:
            patch_parent_checks.append((pos, real))
    
    print(f"\n  Found {len(patch_parent_checks)} patch/fix plugins")
    print(f"  (Detailed parent-child ordering requires per-mod analysis)")
    
    # =====================================================
    # 8. SUMMARY STATISTICS
    # =====================================================
    print("\n\n" + "=" * 70)
    print("8. LOAD ORDER SUMMARY STATISTICS")
    print("=" * 70)
    
    print(f"\n  Total plugins: {len(plugins)}")
    print(f"  ESM files: {len(esm_plugins)}")
    print(f"  ESP files: {len(esp_plugins)}")
    print(f"  Patch/Fix ESPs: {len(patch_parent_checks)}")
    if ground_found:
        print(f"  Groundcover ESPs (should be disabled): {len(ground_found)}")
    
    # Count plugins by prefix patterns
    prefixes = {}
    for p_lower in plugins_lower:
        parts = p_lower.replace('_', ' ').replace('-', ' ').split()
        if parts:
            prefix = parts[0]
            if prefix not in prefixes:
                prefixes[prefix] = 0
            prefixes[prefix] += 1
    
    print(f"\n  Top plugin families (by name prefix):")
    for prefix, count in sorted(prefixes.items(), key=lambda x: -x[1])[:20]:
        if count >= 3:
            print(f"    {prefix}: {count} plugins")

if __name__ == '__main__':
    main()
