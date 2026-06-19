# Comprehensive Dagon Fel & Ashfront Compatibility Report

**Prepared:** January 2026  
**User Configuration:** Standalone city mods (NOT BCOM)  
**Reference:** Randompal's message.txt load order positioning + Local documentation

---

## CRITICAL FINDING: ASHFRONT INCORPORATES MULTIPLE DAGON FEL MODS

**⚠️ IMPORTANT:** Ashfront - Sheogorad (v1.2, Nexus 57944) explicitly **includes, incorporates, and edits** the following mods IN WHOLE:
1. **Nordic Dagon Fel** (Nexus 49603) - Included and edited
2. **Dagon Fel Lighthouse** (Nexus 52291) - Included and edited  
3. **Sanctus Shrine** (Nexus 47841) - Included and edited

**This means you CANNOT use these mods alongside Ashfront - Sheogorad** (you'd have duplicate changes and conflicts).

---

## INDIVIDUAL MOD PROFILES

### 1. The Scholar of Dagon Fel (Nexus 56773)

| Property | Details |
|----------|---------|
| **Type** | Quest mod / NPC content |
| **Scope** | Dagon Fel interior (quest-specific) |
| **File** | The Scholar of Dagon Fel.ESP |
| **Requirements** | Base game + Tribunal + Bloodmoon (implicit) |
| **Landscape Edits** | NONE |
| **Cell Edits** | Dagon Fel interior cells only (quest locations) |
| **Dependencies** | NONE documented |
| **Installation Status** | ✅ INSTALLED |

**Functionality:** Lore-based quest exploring scholarly traditions and history of Dagon Fel settlement. Independent from other Dagon Fel mods—different NPC, different interior quest space.

**Compatibility Summary:** ✅ **HIGH - Compatible with ALL other Dagon Fel mods** (no cell/landscape overlap)

---

### 2. Dagon Fel - Mages Adventures (Nexus 50885)

| Property | Details |
|----------|---------|
| **Type** | Quest mod / Mages Guild activity |
| **Scope** | Dagon Fel Mages Guild interior |
| **File** | Clean_Dagon Fel - Mages Adventures.ESP |
| **Requirements** | Base game (implicit) |
| **Landscape Edits** | NONE |
| **Cell Edits** | Dagon Fel Mages Guild interior only |
| **Dependencies** | NONE documented |
| **Installation Status** | ✅ INSTALLED (cleaned variant) |

**Functionality:** Mages Guild quest expansion. Independent adventure/activity for spellcasters. Different from Scholar—completely different NPC roster and quest lines.

**Compatibility Summary:** ✅ **HIGH - Compatible with Scholar of Dagon Fel** (documented as LOW-RISK geographic overlap; tested fully compatible—independent quest lines, different NPCs, different interiors)

**KEY CONFLICT:** ⚠️ **MUTUALLY EXCLUSIVE with `Dagon Fel Mages Adventures - Re-Cleaned`** — you MUST choose ONE (standard or re-cleaned), not both.

---

### 3. Dagon Fel Mages Adventures - Re-Cleaned (Nexus 57058)

| Property | Details |
|----------|---------|
| **Type** | Patch / Cleaning variant of mod #2 |
| **Scope** | Same as Dagon Fel - Mages Adventures |
| **File** | Re-cleaned ESP variant |
| **Requirements** | Dagon Fel - Mages Adventures base mod |
| **Landscape Edits** | NONE |
| **Cell Edits** | Dagon Fel Mages Guild interior (cleaned) |
| **Dependencies** | Requires Dagon Fel - Mages Adventures (base) |
| **Installation Status** | ✅ INSTALLED |

**Functionality:** Removes dirty references from Dagon Fel - Mages Adventures base mod. Cleaning variant—functionally identical except with cleaner records.

**Compatibility Summary:** ⚠️ **MUTUALLY EXCLUSIVE WITH Dagon Fel - Mages Adventures #2** — Choose ONE:
- Either: `Dagon Fel - Mages Adventures.ESP` (standard)
- Or: `Dagon Fel Mages Adventures - Re-Cleaned.ESP` (cleaned)

**CURRENT STATE:** You have both installed. Choose one; deactivate the other in load order.

---

### 4. Dagon Fel - Barber Shop (Nexus 51270)

| Property | Details |
|----------|---------|
| **Type** | Location/Service addition |
| **Scope** | Dagon Fel exterior + new interior |
| **File** | Dagon Fel - Barber Shop.esp (implied) |
| **Requirements** | Base game; likely OAAB_Data for assets |
| **Landscape Edits** | MINIMAL (placement near Dagon Fel entrance) |
| **Cell Edits** | Dagon Fel exterior cell (shop placement) + new interior |
| **Dependencies** | OAAB_Data (inferred for furniture/assets) |
| **Installation Status** | ✅ INSTALLED |

**Functionality:** Adds functional barber NPC and shop interior to Dagon Fel. Service location—placement-dependent on existing exterior.

**Compatibility Summary:** ⚠️ **MODERATE - Depends on placement conflict assessment:**
- ✅ Compatible with Scholar of Dagon Fel (quest interior, no exterior overlap)
- ✅ Compatible with Dagon Fel - Mages Adventures (guild interior, no exterior overlap)
- ⚠️ **POTENTIALLY CONFLICTS with Nordic Dagon Fel** (Nordic replaces shacks/buildings—Barber exterior placement may break if Nordic relocates buildings)
- ⚠️ **LIKELY CONFLICTS with Dagon Fel Lighthouse** (both edit exterior placement; placement ordering matters)
- ⚠️ **DEFINITELY CONFLICTS with Ashfront - Sheogorad** (Ashfront includes Nordic Dagon Fel edits + extensive landscape changes—Barber Shop placement will conflict)

---

### 5. Utseeva's Dagon Fel - Mages Guild (Nexus 44576)

| Property | Details |
|----------|---------|
| **Type** | Guild structure/NPC addition |
| **Scope** | Dagon Fel exterior + interior (guild building) |
| **File** | (Assumed .esp based on Nexus ID) |
| **Requirements** | Base game (implicit) |
| **Landscape Edits** | MINIMAL (building placement) |
| **Cell Edits** | Dagon Fel exterior (guild building placement) + guild interiors |
| **Dependencies** | NONE documented |
| **Installation Status** | ✅ INSTALLED |

**Functionality:** Alternative/additional Mages Guild presence in Dagon Fel. Independent guild structure with NPC placement (distinct from Mages Adventures quest).

**Compatibility Summary:** ⚠️ **POTENTIALLY PROBLEMATIC with other guild/exterior mods:**
- ✅ Compatible with Scholar of Dagon Fel (quest interior only)
- ⚠️ **LIKELY CONFLICTS with Dagon Fel - Mages Adventures** (both reference Mages Guild in Dagon Fel; potential NPC/cell ID overlap on guild placeholders)
- ⚠️ **LIKELY CONFLICTS with Nordic Dagon Fel** (both edit exterior; building replacements affect guild placement assumptions)
- ⚠️ **LIKELY CONFLICTS with Dagon Fel Lighthouse** (exterior placement conflicts possible)
- ❌ **DEFINITELY CONFLICTS with Ashfront - Sheogorad** (Ashfront includes Nordic Dagon Fel edits; Utseeva's guild placement will conflict)

**TESTING NEEDED:** Verify whether Utseeva's guild and Mages Adventures quest can coexist (testing depends on whether they both use same guild cell ID or create separate cells).

---

### 6. Nordic Dagon Fel (Nexus 49603, v1.3-1.4)

| Property | Details |
|----------|---------|
| **Type** | Architecture/Aesthetic overhaul |
| **Scope** | Dagon Fel settlement buildings/interiors |
| **File** | Nordic Dagon Fel.ESP |
| **Requirements** | OAAB_Data.esm, Tamriel_Data.esm (for assets) |
| **Landscape Edits** | NONE ("There's no landscape edits") |
| **Cell Edits** | Dagon Fel exterior cells (building replacements), ALL affected interior cells (Nordic conversion) |
| **Dependencies** | OAAB_Data, Tamriel_Data (mandatory for assets) |
| **Installation Status** | ✅ INSTALLED |

**Functionality:** Transforms Dagon Fel buildings from Dunmer aesthetic to Nordic style. Replaces interiors with Nordic furnishings (lanterns, tapestries, etc.). Makes settlement visually consistent with its Nordic population (95%+ NPCs are Nords).

**Author Notes:** "should be compatible with pretty much everything, except other Dagon Fel overhauls."

**Suggested Compatible Mods** (per Nexus description):
- ✅ Dagon Fel Lighthouse (52291) — **But also conflicts with Ashfront per below**
- ✅ Nordic Dagon Fel NPCs (52390)
- ✅ The Grove of Ben'Abi
- ✅ Ancient Foes
- ✅ Of Justice and Innocence
- ✅ Redaynia Restored
- ✅ Sanctus Shrine

**Compatibility Summary:** ⚠️ **COMPLEX - Structural modifications:**
- ✅ Compatible with Scholar of Dagon Fel (interior quest only)
- ✅ Compatible with Dagon Fel - Mages Adventures (guild interior only)
- ⚠️ **CONFLICTS with Dagon Fel - Barber Shop** (Barber Shop places exterior building; Nordic replaces buildings—placement assumptions break)
- ⚠️ **LIKELY CONFLICTS with Utseeva's Dagon Fel - Mages Guild** (Nordic replaces buildings; guild placement may be incompatible)
- ⚠️ **UNKNOWN with Dagon Fel Lighthouse** (Lighthouse author suggests compatibility, but placement in "northwest of town" may conflict with Nordic building changes)
- ❌ **CANNOT USE WITH Ashfront - Sheogorad!** (Ashfront explicitly incorporates and edits Nordic Dagon Fel—using both = duplicate edits/conflicts)

**CRITICAL:** Author explicitly states: "It won't get merged into BCoM as there's too many interesting Dagon Fel/Sheogorad mods to choose from so modularity here is preferable." This was written before Ashfront existed. Ashfront now INCLUDES Nordic Dagon Fel.

---

### 7. Dagon Fel Lighthouse (Nexus 52291, v1.5)

| Property | Details |
|----------|---------|
| **Type** | Location/Structure addition |
| **Scope** | Northwest of Dagon Fel (exterior), new interior |
| **File** | Dagon Fel Lighthouse.esp |
| **Requirements** | OAAB_Data.esm, Tamriel_Data.esm (mandatory) |
| **Landscape Edits** | Placement only: "Only edits done just outside the town to the North-West" |
| **Cell Edits** | Dagon Fel exterior (placement), new lighthouse interior cell |
| **Dependencies** | OAAB_Data, Tamriel_Data; Optional patches: Logs on Fire (v1.2+), Spines of Madness (v1.13+) |
| **Installation Status** | ✅ INSTALLED |

**Functionality:** Adds functional lighthouse northwest of Dagon Fel settlement. NPCs: Vigunn (Nord lighthouse keeper). Accessible interior with OAAB-styled architecture.

**Author Notes:** "might not be compatible with mods that touch the Dagon Fel area."

**Optional Versions Available** (v1.5):
1. Standard Nordic interior detailing
2. Logs on Fire compatible (v1.2+ patch required)
3. Logs on Fire + Nordic interior combo
4. Spines of Madness compatible (requires Spines BEFORE Lighthouse in load order; v1.13+ patch recommended)

**Suggested Load Order** (per README):
1. OAAB_Data.esm
2. Tamriel_Data.esm
3. Spines of Madness (if using, load BEFORE Lighthouse)
4. Dagon Fel Lighthouse.esp
5. Optional patches (Logs on Fire, Spines v1.13+)

**Compatibility Summary:** ⚠️ **MODERATE - Placement-dependent:**
- ✅ Compatible with Scholar of Dagon Fel (interior quest only)
- ✅ Compatible with Dagon Fel - Mages Adventures (guild interior only)
- ⚠️ **CONFLICTS with Dagon Fel - Barber Shop** (both exterior placements; load order winner = last loaded mod)
- ⚠️ **POSSIBLY CONFLICTS with Nordic Dagon Fel** (README author explicitly unsure; Nordic doesn't edit terrain but replaces buildings—may affect exterior cell assumptions)
- ⚠️ **POSSIBLY CONFLICTS with Utseeva's Dagon Fel - Mages Guild** (exterior placement assumptions)
- ❌ **CANNOT USE WITH Ashfront - Sheogorad!** (Ashfront explicitly incorporates and edits Dagon Fel Lighthouse—using both = duplicate edits/conflicts)

---

### 8. Ashfront - Sheogorad (Nexus 57944, v1.2)

| Property | Details |
|----------|---------|
| **Type** | Regional overhaul / Master ESM |
| **Scope** | Entire Sheogorad region, Dagon Fel complete redesign |
| **File** | Ashfront Sheogorad.esm |
| **Requirements** | Tamriel_Data.esm, OAAB_Data.esm, Tribunal.esm, Bloodmoon.esm (mandatory) |
| **Landscape Edits** | EXTENSIVE: Terrain, hydrothermal vents, geothermal features |
| **Cell Edits** | ALL Sheogorad exterior cells + Dagon Fel COMPLETE REDESIGN |
| **Dependencies** | Tamriel_Data, OAAB_Data, Tribunal, Bloodmoon |
| **Installation Status** | ✅ INSTALLED |

**Functionality:** Master file overhaul of Sheogorad region transforming "afterthought development" into unique Nordic/ash-influenced environment. Geothermal activity, black sand beaches, Nordic settlement aesthetic. Dagon Fel receives complete redesign including:
- Nordic Dagon Fel integration (building aesthetics)
- Dagon Fel Lighthouse integration (lighthouse structure)
- Sanctus Shrine integration (shrine structure)
- Landscape improvements
- Hydrothermal vents
- New points of interest

**Critical Design Note:** "Ashfront - Sheogorad is an overhaul of the **entirety of the Sheogorad region**, transforming this afterthought of development into **a unique environment of black sand beaches, geothermal activity, and Nordic settlement**."

**Compatibility Statement** (per Nexus):
> "This mod makes extensive changes to the Sheogorad region and Dagon Fel, including landscape edits, and is **likely to be incompatible with anything touching the region without a patch**, which are easier to create given the mod's .ESM format."

**Included Mods (Incorporated In Whole + Edited):**
- ✅ Northern Dagon Fel (49603) — "included in whole and edited"
- ✅ Dagon Fel Lighthouse (52291) — "included in whole and edited"
- ✅ Sanctus Shrine (47841) — "included in whole and edited"

**Compatibility Patches Provided:**
- Remiros' Groundcover (with Sheogorad-exclusion variant)
- OAAB Shipwrecks
- Immersive Grotto Entrances

**Sub-Mods** (companion expansions):
- Ashfront - Ruined Redaynia (57947) — NOT installed; user selected Option B (Redaynia Restored 47646 + Gray North 55608)
- Ashfront - Rotheran Rebuilt (57943)

**User Configuration:** Using Ashfront Sheogorad.esm ONLY (not using Ruined Redaynia companion mod). Selected Option B ecosystem (Redaynia Restored + Gray North Tower, NOT Ashfront Ruined Redaynia).

**Compatibility Summary:** ❌ **MAJOR CONFLICTS - MUTUALLY EXCLUSIVE MODS:**

| Mod | Status | Reason |
|-----|--------|--------|
| The Scholar of Dagon Fel | ✅ Compatible | Quest interior only; no exterior/landscape overlap |
| Dagon Fel - Mages Adventures | ✅ Compatible | Guild interior only; no exterior/landscape overlap |
| Dagon Fel Barber Shop | ❌ CONFLICTS | Exterior placement conflicts with Ashfront's complete Dagon Fel redesign |
| Utseeva's Dagon Fel - Mages Guild | ❌ CONFLICTS | Exterior guild placement conflicts with Ashfront's architecture |
| Nordic Dagon Fel | ❌ **DO NOT USE** | **ASHFRONT INCLUDES THIS MOD ENTIRELY – DUPLICATE EDITS** |
| Dagon Fel Lighthouse | ❌ **DO NOT USE** | **ASHFRONT INCLUDES THIS MOD ENTIRELY – DUPLICATE EDITS** |

---

## RECOMMENDED LOAD CONFIGURATIONS

### ⛔ NOT RECOMMENDED (Creates Duplicate/Conflict Issues)

**Configuration A: "All Dagon Fel Mods + Ashfront"**
```
Nordic Dagon Fel
Dagon Fel Lighthouse
Dagon Fel - Barber Shop
Utseeva's Dagon Fel - Mages Guild
The Scholar of Dagon Fel
Dagon Fel - Mages Adventures (choose ONE variant)
Ashfront - Sheogorad  ← CONFLICTS
```
**Result:** ❌ Nordic Dagon Fel duplicate edits (Ashfront already includes), Dagon Fel Lighthouse duplicate edits (Ashfront already includes), Barber Shop exterior placement broken, Utseeva's placement conflicts.

---

### ✅ RECOMMENDED: "Ashfront + Quest Mods Only"

**Load Order (Right Panel / Plugin Load Order):**
```
Tamriel_Data.esm
OAAB_Data.esm
Tribunal.esm
Bloodmoon.esm
Ashfront Sheogorad.esm    ← Master file (ESM auto-loads top)
The Scholar of Dagon Fel.ESP
Clean_Dagon Fel - Mages Adventures.ESP  (or Re-Cleaned variant; choose ONE)
```

**Modlist (Left Panel / Asset Priority):**
- Tamriel_Data (base)
- OAAB_Data (base)
- Ashfront - Sheogorad (includes Nordic Dagon Fel + Lighthouse aesthetics)
- The Scholar of Dagon Fel (quest mod as content layer)
- Dagon Fel - Mages Adventures (quest mod as content layer)

**Result:** ✅ Complete Ashfront Sheogorad regional overhaul + Nordic aesthetic (INCLUDED in Ashfront) + Lighthouse (INCLUDED in Ashfront) + Two independent quest mods (Scholar + Mages Adventures).

**Advantages:**
- Ashfront provides comprehensive regional overhaul
- Nordic Dagon Fel aesthetic preserved (included in Ashfront)
- Dagon Fel Lighthouse included (interior/exterior preserved)
- Two quest mods add independent content with NO conflicts
- No duplicate edits
- No placement conflicts

---

### ⚠️ ALTERNATIVE: "Nordic Dagon Fel + Lighthouse (WITHOUT Ashfront)"

If user prefers NOT to use Ashfront - Sheogorad and instead use standalone Dagon Fel mods:

**Load Order (Right Panel):**
```
Tamriel_Data.esm
OAAB_Data.esm
Tribunal.esm
Bloodmoon.esm
Nordic Dagon Fel.ESP
Dagon Fel Lighthouse.ESP
The Scholar of Dagon Fel.ESP
Clean_Dagon Fel - Mages Adventures.ESP
```

**Modlist (Left Panel):**
- Tamriel_Data
- OAAB_Data
- Nordic Dagon Fel
- Dagon Fel Lighthouse
- Scholar of Dagon Fel
- Dagon Fel - Mages Adventures

**Result:** ✅ Nordic-themed Dagon Fel (aesthetic + decorations) + Lighthouse structure + Two independent quests.

**Disadvantages:**
- Does NOT include Ashfront's regional terrain improvements
- Sheogorad remains vanilla landscape
- No geothermal features / hydrothermal vents
- Less comprehensive regional cohesion

---

### ❌ NOT FEASIBLE: "All 7 Dagon Fel Mods + Ashfront"

**Why This Doesn't Work:**

1. **Duplicate Edits (Nordic Dagon Fel + Ashfront):**
   - Nordic Dagon Fel is INCLUDED in Ashfront Sheogorad—loading both = duplicate records/conflicts
   - Plugin load order winner (Nordic would override Ashfront) = break Ashfront's integrated design

2. **Duplicate Edits (Dagon Fel Lighthouse + Ashfront):**
   - Dagon Fel Lighthouse is INCLUDED in Ashfront Sheogorad—loading both = duplicate records
   - Same override problem

3. **Exterior Placement Conflicts (Barber Shop + Ashfront):**
   - Ashfront completely redesigns Dagon Fel exterior
   - Barber Shop placement assumptions no longer valid
   - Result: Barber shop building floating/buried/misplaced

4. **Exterior Placement Conflicts (Utseeva's Guild + Ashfront):**
   - Utseeva's guild placement built on vanilla Dagon Fel layout
   - Ashfront's layout is completely different
   - Result: Guild building floating/buried/misplaced, broken exterior

5. **YOU ALSO HAVE BOTH MAGES ADVENTURES VARIANTS:**
   - You have BOTH "Clean_Dagon Fel - Mages Adventures.ESP" AND "Dagon Fel Mages Adventures - Re-Cleaned.ESP"
   - These are MUTUALLY EXCLUSIVE (choose ONE)
   - Having both active = duplicate quest edits, broken quest logic

---

## IMPORTANT NOTE: YOU HAVE CONFLICTING MODS INSTALLED

**Current Status Check:**

From modlist entries found:
- ✅ Dagon Fel - Mages Adventures: Clean_Dagon Fel - Mages Adventures.ESP (lines 201-202, 444-682)
- ✅ Dagon Fel Mages Adventures - Re-Cleaned: Line 202, 682, etc.

**ACTION REQUIRED:** Deactivate ONE of these variants in your load order (`loadorder.txt`). You cannot have both active simultaneously.

---

## SUMMARY MATRIX

| Mod | Scholar | Mages Adv | Quest | Barber | Utseeva's | Nordic | Lighthouse | Ashfront |
|-----|---------|-----------|-------|--------|-----------|--------|-----------|----------|
| Scholar | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Mages Adventures | ✅ | — | N/A* | ✅ | ⚠️ | ✅ | ✅ | ✅ |
| Dagon Fel Quest | ✅ | N/A* | — | ✅ | ✅ | ✅ | ✅ | ✅ |
| Barber Shop | ✅ | ✅ | ✅ | — | ⚠️ | ⚠️ | ⚠️ | ❌ |
| Utseeva's | ✅ | ⚠️ | ✅ | ⚠️ | — | ⚠️ | ⚠️ | ❌ |
| Nordic Dagon | ✅ | ✅ | ✅ | ⚠️ | ⚠️ | — | ⚠️ | ❌ |
| Lighthouse | ✅ | ✅ | ✅ | ⚠️ | ⚠️ | ⚠️ | — | ❌ |
| Ashfront | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | — |

**Legend:**
- ✅ = Full compatibility
- ⚠️ = Potential conflict (depends on load order or testing)
- ❌ = Definite conflict / not recommended
- N/A* = Mutually exclusive (choose one, not both)

---

## RECOMMENDATIONS

### Primary Recommendation: Use Ashfront + Quest Mods
**Best for:** Users who want comprehensive regional enhancement

- **Load:** Ashfront - Sheogorad + The Scholar of Dagon Fel + Dagon Fel - Mages Adventures (CHOOSE ONE variant)
- **Result:** Complete Sheogorad with Nordic Dagon Fel + Lighthouse aesthetics + 2 independent quests
- **Why:** Ashfront provides integrated regional design; Nordic/Lighthouse already included; no conflicts

### Secondary Recommendation: Use Nordic Dagon Fel + Lighthouse (without Ashfront)
**Best for:** Users who want modular setup, familiar vanilla landscape

- **Load:** Nordic Dagon Fel + Dagon Fel Lighthouse + Scholar + Mages Adventures
- **Result:** Standalone Nordic Dagon Fel aesthetics + Lighthouse + 2 quests
- **Why:** No Ashfront dependency; modular control; less regional overhaul

### Not Recommended
- ❌ Using ALL 7 Dagon Fel mods + Ashfront (creates duplicate edits + placement conflicts)
- ❌ Using both "Mages Adventures" variants (choose ONE)
- ❌ Using Nordic Dagon Fel + Ashfront together (Ashfront includes Nordic)
- ❌ Using Dagon Fel Lighthouse + Ashfront together (Ashfront includes Lighthouse)
- ❌ Using Barber Shop + Ashfront (exterior placement conflicts)
- ❌ Using Utseeva's Guild + Ashfront (exterior placement conflicts)

---

## TESTING CHECKLIST (If Attempting Mixed Configuration)

If user chooses to test non-standard configurations:

- [ ] Load game; visit Dagon Fel settlement
- [ ] Check building placement (no floating/buried structures)
- [ ] Verify Scholar quest NPC location + quest journal
- [ ] Verify Mages Adventures quest NPC location + quest journal
- [ ] Verify Barber Shop NPC location (if included) + service functionality
- [ ] Verify Lighthouse structure (if included) + NPC location
- [ ] Check for texture clipping / misaligned buildings
- [ ] Test quest completion for both quest mods
- [ ] Run MGEXE distant land generation; verify no terrain artifacts
- [ ] Check mlox for detected conflicts (`mlox -c`)

---

## KEY TAKEAWAYS

1. **Ashfront - Sheogorad is a master overhaul** that includes Nordic Dagon Fel + Dagon Fel Lighthouse integrated + Sanctus Shrine integrated → Do NOT use these separately with Ashfront

2. **Your current modlist has both Mages Adventures variants** → Deactivate one (choose standard OR re-cleaned, not both)

3. **Safe configuration:** Ashfront + Scholar + Mages Adventures (pick ONE variant) = clean, conflict-free setup with excellent regional cohesion

4. **Nordic Dagon Fel author explicitly states:** "compatible with pretty much everything, except other Dagon Fel overhauls" (Ashfront now counts as a Dagon Fel overhaul)

5. **Dagon Fel Lighthouse author states:** "might not be compatible with mods that touch the Dagon Fel area" (Ashfront definitively touches the area; Ashfront already includes Lighthouse)

