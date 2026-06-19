================================================================================
MERGE RULES FROM MOD READMES
================================================================================
Scanned: C:\Games\Morrowind mods\Mods (all *eadme*, README*, *.txt, *.md in Docs/readme paths)
Date: 2026-03-10

This document summarizes merge-related guidance found in mod readmes. Two main
merge types exist:
  1. Merged Dialogues (TESTool) - merges DIALOGUE records
  2. Merged Objects / Leveled Lists (TES3Merge, Wrye Mash, TESTool) - merges
     game objects, leveled lists, etc.

================================================================================
SECTION 1: DO NOT MERGE (Explicit Warnings)
================================================================================

--- Merged Dialogues (TESTool) - DO NOT USE ---

LGNPC (all installments)
  * LGNPC_Aldruhn, Ebonheart, IndarysManor, Khuul, NoLore, PaxRedoran,
    SecretMasters, SeydaNeen, Suran, TelUvirith
  * "Do not use merged dialogues.esp (from TESTool) with this plug-in
    (or any other LGNPC installment)!"
  * Source: LGNPC_*_Readme.txt

KS Julan Ashlander Companion
  * "Do NOT clean this mod with TESTOOL, it doesn't need it. Evil GMSTs have
    already been cleaned. Do NOT use Merged Dialogues, it will probably break it."
  * Source: Julan_Ashlander_Companion_3.0_Readme_incompleteandinprogress.txt

--- Merged Objects - EXCLUDE OR USE WITH CAUTION ---

Creatures and Critters
  * Default: "If in doubt, do as all previous versions of Creatures, and don't
    include it in Merged Objects, and don't activate this esp."
  * Reason: Script spawning issues when Creatures is merged.
  * Optional: "Creatures Merged Objects Fix.esp" loaded after merged objects
    MAY allow including Creatures. Author: "I will be honest, this may or may
    not work."
  * Source: Creatures XI Readme.txt (in Creatures and Critters docs)

================================================================================
SECTION 2: MERGE REQUIRED / STRONGLY RECOMMENDED
================================================================================

--- Run TES3Merge (or equivalent) before playing ---

Landmarks
  * "You *must* make sure to run TES3Merge before playing the game with
    this mod active."
  * Load near end of load order, after landscape overhauls.
  * Source: Landmarks Readme.txt

Tea Merchants (Ashfall addon)
  * "Also you ABSOLUTELY MUST use TES3Merge to merge your levelled lists
    and objects."
  * "AND YOU MUST MERGE YOUR LEVELED LISTS" (when using Wares/F&F)
  * Source: teaMerchants.txt

OAAB Creature Loot
  * "This mod MUST be used with an object merger. tes3merge is the recommended
    tool to use."
  * Source: OAAB Creature Loot.txt

--- Merge leveled lists and/or objects ---

Wares Ultimate
  * "Merge objects and lists with tes3merge"
  * Source: Wares 2pt0 read me.txt

Booze for Purists
  * "Merge levelled lists and objects"
  * Source: Booze for Purists Readme.txt

Creatures and Critters
  * "!! as usual, be sure to merge your levelled lists and objects"
  * (Object merge: see Section 1 for caution)
  * Source: Creatures and Critters Readme.txt

Korana's Mods for Wares
  * "MERGE YOUR LEVELLED LISTS"
  * Source: Korana's Mods for Wares Readme.txt

Hilgya the Seamstress for Wares
  * "Merge your levelled lists"
  * Source: Hilgya for Wares Readme.txt

The Imperial Dwemer Society
  * "Be sure to merge your levelled lists as this mods adds and modifies them."
  * Source: The Imperial Dwemer Society Readme.txt

More Gems (Shinies)
  * If another mod changes same leveled lists: "merge objects and/or leveled
    lists. Use TESTool - 'Merge objects for active plugins' and 'Merge leveled
    lists for active plugins'."
  * Source: More Gems README.txt

Neo's Unique Creatures
  * "If another mod changes creatures in any way, you may have to 'merge objects'
    with TESTool."
  * Source: Neo's Unique Creatures.txt (in Creatures and Critters docs)

Roaring Arena - Betting and Bloodletting
  * "Merge your leveled lists"
  * Source: Roaring Arena Readme.txt

Shinies
  * "Merge levelled list and objects"
  * Source: Shinies.txt

Trays Itemized MWSE
  * "Merge leveled lists with your prefered leveled list merger tool"
  * Source: TraysItemizedMWSE-readme.txt

Vintage Morrowind (Alcoholic beverage mod) & Vintage Morrowind for Tamriel Rebuilt
  * "Run TES3Merge or other level list merge program"
  * Source: VintageMorrowind_ReadMe.txt

The Key Mod
  * "If you use lots of other mods, it is advisable to merge your objects with
    MMOG" (Morrowind Merged Objects Generator)
  * Source: The Key Mod README.txt

================================================================================
SECTION 3: MODS THAT NEED MERGED OBJECTS TO AVOID CONFLICTS
================================================================================

Interesting Outfits - Ashlanders
  * "Will conflict with mods that edit Ashlander npcs without Merged Objects."
  * Source: Readme.txt

Magnificent Soul Gems (Mamaea Awakened)
  * "Any mod that modifies Elbert Nemarc in any way will conflict without
    using merged objects via tools like TESMerge."
  * Source: Magnificent Soul Gems Readme.txt

Better Clothes Complete (and mods that change same clothes)
  * "Any other mods that make changes to the same clothes this mod changes
    will conflict. To use both at the same time, you will need to generate a
    Merged Objects .esp using TESTool or SmartMerger."
  * Source: More Better Clothes Readme.txt

Flora Glow
  * "If you use this mod with a herbalism mod such as Herbalism Redux... you
    must use TESTool or a similar utility to merge changes to objects."
  * Source: Flora Glow ReadMe.txt

================================================================================
SECTION 4: CONDITIONAL / SPECIAL NOTES
================================================================================

Better Clothes Bodypart Race Fix
  * "It is safe to merge this mod with Better Clothes as long as you make sure
    the changes from this mod override."
  * Load order: "Load this patch after Better Clothes Complete.ESP" (Bodypart
    Race Fix must override; keep it after Better Clothes Complete in modlist).
  * Source: More Better Clothes Readme.txt, Bodypart Race Fix README.txt

Uvirith's Legacy (add-ons)
  * "DO NOT CLEAN these add-ons. They have already been cleaned with tes3cmd
    and EE. TESTool will break some of them."
  * Note: This refers to TESTool cleaning, not merging.
  * Source: UL_READMEFIRSTIMEANIT.txt

--- TES3Merge.ini exclusions (existing) ---

LGNPC_TelMora - OAAB_Tel Mora.esp = false
  * Set under [FileFilters] to avoid natesse script issue.
  * Source: TES3Merge.ini

================================================================================
SECTION 5: SUMMARY
================================================================================

DO NOT:
  - Use Merged Dialogues (TESTool) with LGNPC or Julan
  - Include Creatures and Critters in Merged Objects (unless using optional
    Creatures Merged Objects Fix.esp and willing to risk script issues)

MUST / SHOULD:
  - Run TES3Merge before playing when using Landmarks or OAAB Creature Loot
  - Run TES3Merge when using Tea Merchants (Ashfall addon)
  - Merge leveled lists and objects for Wares, Booze, Creatures, Korana's Mods,
    Hilgya, Imperial Dwemer Society, Roaring Arena, Shinies, Trays Itemized MWSE,
    Vintage Morrowind; merge objects for The Key Mod when using many mods

CONFLICT RESOLUTION:
  - Use Merged Objects when running Interesting Outfits - Ashlanders + mods
    that edit Ashlander NPCs
  - Use Merged Objects when running Magnificent Soul Gems + mods that edit
    Elbert Nemarc
  - Use Merged Objects when combining Better Clothes with other clothes mods
  - Use TESTool to merge object changes when using Flora Glow with herbalism mods

================================================================================
