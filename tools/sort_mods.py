
import csv
import re
from difflib import get_close_matches

def load_master_list(filepath):
    master = {}
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            if not row or row[0].startswith('#'):
                continue
            priority = row[0]
            name = row[1]
            master[name.lower()] = (priority, name)
    return master

user_mod_list = """
DLC: Tribunal
DLC: Bloodmoon
Patch for Purists
Unofficial Morrowind Official Plugins Patched
Morrowind Optimization Patch
Expansion Delay
[Fixes]
Expeditious Exit
Reputation Fixes
Skill Increase GMST Fix
Quest Skill Reward Fix
Adamantium Ore Fix
Master Index Journalfix
Dubdilla Location Fix
[Dependencies, Resources, & New Lands]
Tamriel_Data
OAAB_Data
OAAB_Data HD
SOV_Data
Ancient Nordic armor (modders resource)
Tamriel Rebuilt
Project Cyrodiil
Skyrim Home Of The Nords
Tamriel Rebuilt - Wells - Cities
Tamriel Rebuilt - Wells - Settlements
Waters of Morrowind
Solstheim - Tomb of the Snow Prince
Upscaled TotSP Textures
Solstheim Graphical Replacer
TOTSP - Patch for Purists Patch for PfP 5.0.6
Windhelm - City of the Kings
Rise of House Telvanni v1_52
Rise of House Telvanni - 2.0
ROHT - Flask mesh update 2015
LDM - Context Matters (load before Juniper Twin Lamps)
[User Interface]
Subtle Animated Menu Background Assemble
Vanilla Style HD Icons for Attributes and Skills
Faithful HD Cursors (1080p)
Antiscamp's Cursor
Tooltips Complete
Alchemical Knowledge
Better Questlist
Better Readable Beauty Font
Better Dialogue Font
Ownership indicator - Red Hand from Oblivion
UI Expansion
UI Expansion fEnchantmentMult Tooltip Patch
Slim Stats
Hotkeys Extended
Visible Alchemy Success Chance
Left Gloves User Interface
Quick Equip
Right Click Menu Exit
Seph's Library
Seph's HUD Customizer
Seph's Inventory Decorator
Seph's Inventory Decorator 1.2.0 CE Enchant Patch
Safebox's Compass
Thirst Hunger HUD Bars
Perfect Placement
MWSE Clock Block
MWSE Scroll Icons
Calendar
inom - Inventory mouse wheel
Simple Progress Bars
OAAB Classes
OAAB Creature Loot
OAAB Leveled Lists
[Meshes]
Project Atlas
Project Atlas - Smooth BC Mushrooms Patch
Intelligent Textures
Graphic Herbalism - MWSE and OpenMW Edition
Graphic Herbalism v1.04 Null Patch
Project Atlas - Graphic Herbalism Patch
Snowy Holly Bushes_Patch
Elegant Hlaalu
Elegant Hlaalu Updates for Project Atlas
Oriental Mesh Improvements
Better Meshes plus Optimization
Properly Smoothed Meshes
MOAR Mesh Replacers
Correct Meshes
Overlooked Meshes Replacer
RR Mod Series - Better Meshes
Correct UV Rocks
Pherims Detailed Correct UV Rocks
Dwemer Mesh Improvement
Dwemer Pottery Replacer
RR - Better Redoran Architecture
SaintJ's Dunmer Stronghold Replacer - Parallax - PBR
RR - Better Skulls and Bones
RR - Better Crystals 1.0
RR - Better Crates and Barrels V1.1
Ingredients Mesh Replacer
Fix those bastard rope fences
Glow in the Dahrk
Glow in the Dahrk - Normal and Specular Maps
Project Atlas - GiTD Patch
Cutting Room Floor
An Addendum to Tamrielic Lore Data
Bumpity Bump
17 Percent Faster Walking
[Visuals]
Watch the Skies - Dynamic Weather and Sky Effects
Window to Aetherius
Enhanced Aetherius Skye
Aetherius Desaturated and Lowered
Here comes the sun... glare
Vurt's Morrowind Visual Resurgence
MVR - Vurts OAAB Retexture
MVR - Vurt's OAAB Retexture (Normal Mapped)
SaintJ's Tapestry Replacer - Parallax
Dwarven Head Statue Retexture
One True Faith - Saints and Frescoes Retexture
Landscape Waterfalls MW
Better Waterfalls
Waterfalls Tweaks
Remiros' Ascadian Isles Trees 2
Vurt's Animated BC Trees
Vurt's Animated Ascadian Isles Trees
Graht Morrowind Swamp Trees
Comberry Bush and Ingredient Replacer
Blue Kanet Organic Integration
Bountiful Blue Kanet
Bitter Coast Scum Replacer
Lustrous Pearls
Vurt's Silt Strider Retexture
Imperial Stones Retextured
Telvanni Fireplace Replacer
Telvanni Lighthouse in Sadrith Mora
Telvanni Sea Beacons
Scrolls of The Nine Barriers
[Items]
Arukinns Better Books and Scrolls
Long Live The Glassware - Retexture
Transparent Bottles v3.0 PBR
Vintage Morrowind - Alcoholic beverage mod
Vintage Morrowind for Tamriel Rebuilt
RR - Remiros' Alcohol HD
Drunk in Morrowind (MWSE)
Stav's Stuff - Booksets
Book Jackets Complete Collection HD
Book Jackets by RandomPal
Book Menu Edits
Last Voyage of the Deep Sea Mariner book
Daedric 6th House Chalk
TR Data Painting Edits
Uncharted Artifacts
Vivec's Ash Mask
Solthas Sixth House Amulet
Portrait of Crassius Curio
Necromancer's Amulet Replacer
Skeleton Key Replacer
Actually Unlimited Skeleton Key
The Vampire's Parasol - Prevents Sun Damage
The Key Mod
[Lighting]
Glowing Flames
Improved Lights for All Shaders
Project Atlas - ILFAS Patch
Dunmer Lanterns Replacer
Wonders of Water
True Lights and Darkness
True Lights and Darkness - Necro Edit
L.O.L. (Less Orange Lights)
Darkening
Magical lights for Telvanni
Temple Shrines Glow
Flora Glow
Glowing Atronachs 1.01
Elemental Effects Retexture
MVR - Vurt VFX Patch
Glowbugs Automated
Fireflies
Nocturnal Moths
The Midnight Oil - Lighting Overhaul
Let There Be Darkness - Lua Lighting Overhaul
Let There Be Darkness Config
Lit and Smoking Skooma Pipe
Remiros' Groundcover
Remiros Groundcover Textures Improvement
Project Cyrodiil Grass
Vurt's Groundcover
Vurt's Groundcover Land Textures
Vurt's Bitter Coast Trees II
[Places]
Cloud Storage Warehouse - storage resource for packrats
The Talanian Estate
Bal Foyen Seaside Home
Tamriel Rebuilt Bal Foyen House for Sale
Daifathom Retreat
Helnim Housepod
HelnimHousepod-CloudStorageAddon
Brina Cross House for Sale - A Project Cyrodiil Player Home
Karthwasten House for Sale - Wheatfield Home
The Crimson Watch
Nerevar's Pocket Sanctuary
Carefully Cluttered Cozy Cat Cottage
The Waters of His Glory
Bustling Vivec
Concept Art Palace - Simplified Patch (RandomPal)
Library of Vivec Overhaul
Library of Vivec Overhaul - TR Patch
Passage of Prayers - High Fane Corridor Overhaul
Lively Black Shalk Cornerclub
Lore Accurate Arena
Lore Accurate Arena with Skywind Arena Open
Skywind Concept Art Arena
Foreign Quarter Market Square
Vivec Lighthouse
Little Landscapes - Path to Vivec Lighthouse
Vivec Lighthouse Keeper - Questline
Meteorite Ministry
Akulakhan City
Ruined Molag Mar
Molag Mar Light Addon
Sload and Slavers
Sload and Slavers Upscaled Textures
Sloadic Transports
Sloadic Transports Upscaled
Sload and Slavers Ruined Molag Mar Patch
Concept Art Molag Amur Region - The Great Scathes
Immersive Mournhold
Almalexia's Chamber Overhaul
Dune Balmora
Property in Town
Morrowind Crafting Houses 1.1
Balmora Guilds Expanded
Balmora - South Wall - A Thieves Guild Hideout
Balmora Gravemarket
Balmora Outskirts - Stoneflower trading post
Balmora Bathhouse - Revisited
Balmora Boat Service
Even Seedier Eight Plates
Moriel Balmora Apartment
Believably better Caius Cosades home. More storage containers. Vanilla friendly
Exquisite clothing merchant in Balmora and Higher enchantability gear
OAAB Livelier Lucky Lockup
OAAB Better Caldera Interiors
Heleran Tomb Replacer - a tomb under Nedhelas House in Caldera
Caldera
Caldera - LuceLW Compatibility Edition
Caldera Palisade
Tamrielic Treasures - A Caldera shop with mannequins
Caldera Legion Barracks - check for compatibility
Caldera Mages Guild Expanded
Caldera Governors Manor Redone
Varo Manor
Caldera Mine Expanded - Simplified and bug-free
BCOM Rocky West Gash
Vanilla-friendly West Gash Tree Replacer
Luminous lanes of the West Gash
Luminous Lanes West Gash - BCOM - Caldera Mine - interlop
Caldera Priory and the Depths of Blood and Bone
Caldera Priory and the Depths of Blood and Bone HD
Ald'ruhn
Rat in the Pot - OAAB-ified and TR'd
Game of Three Cups
Of Bones and Barbarians An Ald Ruhn Blacksmith
Properly cluttered Ald Velothi
Heart of the Velothi - Gnisis
Reclaim Gnisis
The Banshee - Player home - New dock and Boat travel from Gnisis
RR Mod Series - Better Gnisis Arch
Of Eggs and Dwarves - Gnisis Eggmine and Bethamez Overhaul
Vurt's Groundcover fix for Gnisis by Frankstahl
Ethereal Magic in Gnisis
Stav's Boxes - Gnisis Minaret
Ald Gash - a Redoran Lighthouse
Maar Gan - Town of Pilgrimage
The magic rock of Maar Gan
Maar Gan Walls - The Bulwark of St. Roris
Lady of Maar Gan
Markgran Forest (Maar Gan Forest)
Sadrith Mora - Seat of Power of House Telvanni
Of Musk and Mer - A Sadrith Mora Tale
Of Murk and Mussels - A Sadrith Mora Trader
Of Melodies and Moonlight - A Sadrith Mora Artist
Sadrith Mora - OAAB Market
Sadrith Mora Market Mushroom
Tel Aruhn Chronicles
Tel Aruhn Chronicles - Purist Edition (ESP Replacer)
Tel Aruhn Chronicles - Grass Patch
Telvanni Council Hall Enhanced
OAAB Tel Mora
Tel Mawia
Tel Branora Expansion
Tethered Tel Branora
Kumarahaz - The Bandit Lair
4. Tales of Tel Branora and Kumarahaz Patch
Telvanni Beacon Mushroom Caps
Shroomdoliers and a Fishrooman
Marbled Zafirbel Bay
Marbled Zafirbel Bay - Update
Marbled Zafirbel Bay _ Darkstone Variant
Baram Ancestral Tomb
Baram Ancestral Tomb - Marbled Zafirbel Bay Compatibility Patch
Azuras Coast Redone
Azura Star HD
The Ashlanders
Ashlander Lanterns Retexture - Aestetika of Vvardenfell
Ashlander Bugs Carapaces Retexture - Aestetika of Vvardenfell
Yurt Crafting
Vurt's Northern Ashlands Overhaul
Immersive Ashlands and Red Mountain
Tales from the Ashlands - The Great Hive Baan Binif
White Suran 2 - MD Edition
Suran - The Pearl of the Ascadian Isles
Hanging Gardens of Suran
Botanical Haven - Suran Apothecary Redux
Suran - Oran Manor Gardens
Suran - Oran Manor Gardens - White Suran Patch
Atmospheric Delights 2.0
Atmospheric Delights Patch - White Suran
Immersive Seyda Neen
The Secret Trading Hub - Seyda Neen
Seyda Neen Player Home 418
Swamp Stump Sanctuaries
Newer Gnaar Mok
Secrets of the Crystal City
Sixth House Pirates
OAAB - Foyada Mamaea
Ebonheart Underworks
The Ebonheart Lighthouse
Alternate Khuul
Cool Khuul Docks
Khuul - Reluva Lleran's Shack
Tirram Terala's Treasure Trove of Trinkets
The Enchanting Emporium (aka The Telvanni Abolitionists)
URH - Khuul
Dagon Fel Lighthouse
Nordic Dagon Fel
Utseeva's Dagon Fel - Mages Guild
Dagon Fel - Barber Shop
Ashfront - Sheogorad
Raven Rock Enhanced
Raven Rock HD
Raven Rock Smithy
Raven Rock Trader
Factor's Estate Extended
The Stone Halls of Solstheim - Reforged
thirskexpandedv
Thirsk Expanded-TOTSP compatible
Landscape Overhaul for The White Wolf of Lokken Mountain
Landscape Overhaul for the White Wolf of Lokken Mountain and STOTSP 2.3 Patch
Solstheim Mage Tower Lite for TOTSP
The Search for the White Wave
Iceholme Retreat
Frostmoth NPC Fixes (Stationary Guards and Zeno sells hammers)
Solstheim Rumor Rewritten
Tomb of the Snow Prince - PA and GitD Patch
Uvirith's Legacy - 3.5
Building up Uvirith's Legacy
Uvirith's Manor
Uvirith's Legacy Secret Lab QoL
Mora Uvirith Dark
Mora Uvirith Dark - Creature Spawn Remover
Uvirith's Legacy - 3.5 and ROHT 1.52 Compatability Patch
Uvirith's Legacy - Tamriel Rebuilt 24.12 Add-on
Clockwork City Reborn
Clockwork City Reborn HD
Clockwork Hamlet
Imperfect Head HD
Sotha Sil Expanded
Tel Fyr - A Village in Mourning - PHC
Corprusarium - Sorrow Heart of Tel Fyr
Tel Fyr Compatibility Patch
Dunirai Town
The Doors of Oblivion
The Doors of Oblivion Full Upscale
The Doors of Oblivion 1.4 latest .esp only
The Doors of Oblivion Patches - Ashfall & Summoning
The Doors of Oblivion 1.4 Extras and Fixes
The Doors of Oblivion 1.4 Patch
Daedric Shrine Overhaul FULL
Web of Mephala Morag Tong Headquarters
Joinable Sixth House - So to Speak
Beware the Sixth House (Sixth House Overhaul)
Firewatch Markets Restored
Magical Mainland Homes
PTR Tapestries and EEC assets on Vvardenfell
Kogoruhn Expanded
Mamaea Awakened
Ashir-Dan Overhaul
Berandas Overhaul
Koal Cave Overhaul
Selfishness of the Sea
The Wake of Hanin - Ibar-Dad Overhaul
Dwemer Legacy Reforged - Arkngthunch-Sturdumz
Vennin's Punabi Overhaul
Vennin's Abernanit Overhaul
Vennin's Mannammu Overhaul
Vennin's Pulk Overhaul
Vennin's Shal Overhaul
Vennin's Ulummusa Overhaul
Vennin's Addamasartus Overhaul
Patch - Vennin's Addamasartus Overhaul and 1John418 Help a Khajiit reach the City of Good People
Redaynia Restored
Gray North - Ruined Redaynia
Gray North - Ruined Redaynia - Dungeon Only
Ashfront - Ruined Redaynia
Whispers of Hermaeus Mora or Forgotten Depths of Ald Redaynia
Memento Mori
We will go to mount Assarnibibi
The Mountain of Fear
Unnamed Isle
Concept Art Ghostfence Enhanced C.A.G.E
Valley of the Wind Overhaul
Valley of the Wind Atmospheric Enhancements
RR Mod Series - Holamayan Monastery Replacer
Aldmeri Towers of Vvardenfell and City Ruins of Bal Fell
Balmirak
Balmirak 3 Remiros
Minor Plantations Redone
Concept Arts plantations
Mudcrab Island
Mudcrab Island TLAD-BCOM Patch
Orange Narsis - Shipal-Shin wall retexture
The Waterfall House - Orange
Bell Towers of Vvardenfell - Balmora Bell Patch
Bell Towers of Vvardenfell - Suran Bell Patch
Bell Towers of Vvardenfell - Gnar Mok Bell Patch
Bell Towers of Vvardenfell - Dunmer Bell Sound Patch
RF-Real Furniture
An Addendum to Tamrielic Lore Main
Morrowind Modding Community Ancestral Tomb
[Model Retextures]
Animation Compilation
Better Bodies ZW
Royal Barenziah
HD Heads - A Female Face and Hair Replacer
Diverse Khajiit - New and Improved
Max' Glow (Enchanted glow retexture)
Subtle Magic Glow
Vurt's High Elves Retexture
MacKom Hairs
Better Clothes Complete
Vurt's Better Clothes Retexture
RR - Robe Overhaul
Retext Good clothes or Galleo_Good_Clothes_RB_1.1
Better Robes
Better Robes - Updated Tamriel Rebuilt Patch
Indoril Glass Armor
Everything Must Glow - Indoril Glass Armor
Better Steel Armor HD
Vurt's Armors and Weapons Retexture
Everything Must Glow - OMI Daedrics
Yet Another Guard Diversity
Interesting Outfits - Cultists
Interesting Outfits - Imperials
Interesting Outfits - Ashlanders
Interesting Outfits - Cultists - Dark Brotherhood mods - Compatibility Version
Interesting Outfits - SHOTN Guards
Interesting Outfits - Project Cyrodiil Guards
Interesting Outfits - Tamriel Rebuilt Guards
Interesting Outfits - Solstheim
Mage Robes
Divine Eater Redux
Divine Dreugh Redux
Dwemer RPG
Weapon Sheathing
Weapon Sheathing Fix
[Quests Guilds Factions]
OAAB Brother Junipers Twin Lamps
Fives toes guild
Astrologian's Guild
Barristers Guild - Old Ebonheart Questline
Imperial Employment Office (MD Edit)
The Imperial Dwemer Society
The Imperial Dwemer Society Refreshed
Join the Dissident Priests
Tamriel Rebuilt Introduction Quest - Help a Khajiit reach the City of Good People
Temple Master
Sotha Sil Treasure Hunt
Sotha Sil Treasure Hunt 2
The Scent of Suspicion
Therana vs Trerayna
The Scholar of Dagon Fel
Dagon Fel - Mages Adventures
Dagon Fel Mages Adventures - Re-Cleaned
The Garden of Dreams
Legacy of the Blades
Skyrim Mission Skyrimised
Magical Missions Recharged
Olive the Enchanter
Velkyr's Unpaid Internship
A Cold Cell - A Quest Mod
The Sanguine Rose
The Devil's Doorstep
The Fires of Orc
Maggots and Graverobbers
Vivec's Memento
Pilgrims in Peril
Pilgrimage of Storm and War
Crown Document Analysis
Crown Disputed Chapters
Crown Nerevarine Account
Fate of Morrowind
OAAB Brother Junipers Twin Lamps extended cut patch
[Gameplay]
The Crafting Framework
Skills Module
Magicka Expanded
Light Decay
mwse Containers
MWSE Containers Extended
Just Drop It
All Races and Classes Unlocked - Vanilla and Tamriel_Data
Remastered Rebalance Redux - Races Birthsigns Spell Effects Potions Economy Thief Experience and more
Tribunal Rebalance
Bloodmoon Rebalance
Tribunal Facelift
Less Lame Leveled Spawns
Expansions Integrated
MWSE-Lua NPC Birthsigns
On the Cusp - A Birthsign Mod
Written in the Stars - A Birthsign Mod
Chalk 30
Wares Ultimate
Simple Sleep Cot for Wares
Chalk for Wares
Price Balance (TR)
Buying Game
Combat Enhanced - MWSE Edition
Stealth Improved
Nimble Armor
Skillful Sneaking
Pickpocket
Sneaky Strike
Distraction
Lua Lockbashing
Poison Crafting
Masked Helmets Blight Resist
Great Service
Give a Gift
Ashfall - A Camping Survival and Needs Mod
(AshFall) Axe Additions
Rev's Ashfall Patches
More wells - an addon for Ashfall
Tamriel Teas for Ashfall
Blue Kanet Tea
From the Archives - Stuporstar's The Tea Mod
The Tea Shop in Old Ebonheart
Tea Merchants - an addon for Ashfall
Interop for Ashfall and Stuporstar's Tea Mod
Secret Recipes from NPCs
Taddeus' Foods of Tamriel
Vvardenfell Ablutions - A Bathing Mod
Vvardenfell Ablutions Eight Plates Patch
BoV_addon
Children of Morrowind for BCoM and TOTSP Patch (RandomPal)
Luce's Children of Morrowind Quality of Life Patch
Beast Race Upscale For Emmas Children Of Morrowind
Children of Morrowind Improved Audio Patch
Julan Ashlander Tomb of the Snow Prince Compatibility
Julan BCOM TOTSP patch
Julan Ashlander Companion BCOM Patches
Julan Ashlander Companion v3.0 Patches
OIIA Cat (Ethel) Follower
Companionable Cats - featuring Cait's models
The Guar Whisperer
Kill Command
Silt Striders in the Wild
Improved Temple Experience
Astrology Shrines
Entertainers Expanded
Improved Inns Expanded
Bardic Inspiration
Enchantment Services Redone - ESR
Adjustable Enchantment Capacity
Bigger Enchant Pools and Constant Effect
MM - Cast-On-Swing Enchantments
Enchant Drain - MWSE
Tools of the Secret Master
Secret Master apparatus restored
Talking Matters Remastered (Speechcraft Overhaul)
SmoothTalker - Speechcraft and Persuasion overhaul
Creatures and Critters
Crabs Diversity
Skylamps
Cave Rat Remastered (Mihail Creatures)
Petting the Scribs n' Shalks
Peaceful fish and Cephalopod
Return of the King - Karstaag Overhaul
Ultimate Fishing
Gardening and Farming
Chess Mod
Light a Candle - Project Cyrodiil
Daily Training
The Dream is the Door
Lucid Disturbing Dreams
What The Heart Kneads
Map and Compass
Map and Compass - Morrowind Road Map
Landmarks
[Extras]
MultiEnchant
Easy Escort
Andromedas Fast Travel
CREEPING - A Very Simple Underhaul that gives him more gold
Simple Service Refusals BEGONE
The Counting Plume - Cliffracer Counter
House Portal - Gain a Stronghold at the End
Real Signposts
Roadmarkers by ddfields
Unique Tavern Signs for Tamriel Rebuilt
Missing Dialoge Additions
Clayby's Cream Cheese and Cherry Cake
MOMW Patches
2008 Suzuki Swift 1.3L GL
[Sound]
AURA - A Sound Overhaul Mod
Character Sound Overhaul
Enhanced Music Overhaul
Idle Talk
Ashlander Voices
MUSE 2 - Morrowind Music System Extended
Soule Sounds for Morrowind - Playlists
Soule Sounds - TR Playlists
Sea of Sound
Quest Voice Greetings
Minor patches and fixes - Tamriel Quest Voices
Shut the Fuck Up Cliff Racers
[Experimental]
Vvardenfell Animated Main Menu
Lucky Loot
Hidden Sea Loot
Hidden Grotto Loot
Wading in Water MW
Moving Minecarts
Nine-holes
Borrowed Time
More Merchant Gold (Tamriel Reuilt)
Replica Crafting MWSE
Saturalia Postcards - A Seasonal Errand
The Tamriel Rebuilt Christmas Special
Holidays Across Tamriel - Vvardenfell
Gluhwein 2022 - Seyda Neen
OAAB Pomegranates
Tales and Tallows - Pelagiad's Night (Halloween Mod)
md_boo_1.1
Headless Horseman (Halloween Mod)
TR ugly deprecated red cubes fix
Diseases Restored
Plaguebearer
Welcome to McDagoth's
Perry's Odd Barrel (Essential Items)
Immersive Morrowind
[MGE XE]
MWSE Config
TR and PT Distant Land Warnings Fix
MGE XE - Distant Land Generation Texture Error Fix
Apels GammaCorrection Shader Fixed
STEP Shaders Compilation 1.2
MGE XE Shader Pack
Morrowind Graphics Guide Shaders
Xerlut Shaders
Ultra Bloom
MGE XE Watercolor Shader
The Bauglette Palette for MGE XE
Enhanced Water Shader for MGE XE
Krokantor's Enhanced Water Shader (Blue) Updated
Krokantor's Enhanced Water Shader (Green Blue) Updated
Improved Water Shader for MGE 3.8 (v.06a w Waves)
Improved Water Shader for MGE 3_8
Underwater Effects Vurt (Bluer Horizon)
Eternal Shine
Vapourmist - A Cloud and Mist Mod
Heat Haze - A MGE XE Shader Mod
Heat Haze v1.1 Null Patch
Skoomaesthesia
Modernized 1st Person Experience (MWSE)
Sneak Beneath - a Stand Alone add-on for Modernized 1st Person Experience (MWSE)
Skip Tutorial
TES Construction Set fixed _ Morrowind Steam GOTY - GOG - Bethesda.net _ English - French (TESCS)
Smart Take
Quicker Keys
Abot Mod List Panel
Slo Mo
Abot Slo Mo
Abot Now Playing
Abot Gameplay tweaks w Close Inspection
Poison Crafting Compatibility Patch for Inventory Sorter by abot
MGE XE UF
Baar Dau - Ministry of Truth
Tel Uvirith Extended
TR Firemoth Remover
MVR - Vurt's OAAB Low Res Retexture (Normal Mapped)
MVR - Vurt's OAAB Retexture Lower Res (Normal Mapped)
Vurt's MVR Normal Mapped (Lower Res Version)
Better Bodies meshes for MacKoms heads Fixed Pluginless
BetterClothesMissingHandsFix
Galleo Races Redone Pluginless
Light of Earendil's Star
Vanilla friendly wearables expansion
Blank Uniques
Locket of Jiub
Morrowind Jean Shorts
Khajiiti Nightshade Garb
Vash Trenchcoat by Junkmail
SM Dress Gown Set
Melchior's Magnificent Manuscripts
Directional Sunrays for Glow in the Dahrk
Shinies
Luxurious Luminescence
Shimmerene Soiree - BB
Vidi's Velvet Vesture
Animated Ectoplasm and Daedra's Heart
The Spell Tomes - Magic Books of Morrowind to Study and Cast to
Decorative Candles
Resdayn Sonorant Apparati - Instruments of Tamriel
Weird Science
It's Just Rum
Interesting Urns
Trays Itemized MWSE
Lord of Skooma (and beverages)
Daggerfall Book Collection
Collectable Dwemer Cards
Marbles of Morrowind
Magnificent Soul Gems
Actual Dwemer Puzzle Box
Tome of Spell Making n Hammer of Enchanting
Telvanni Magister Robes
Telvanni Magister Robes Patch for OAAB Tel Mora
Expanded Loot - Food and Dishes
Epic Plants
Epic Plants - Atlas BC Mushrooms Textures
OAAB - Tombs and Towers
OAAB Shipwrecks
PTR Weapons and Armor on Vvardenfell
Of Pillows and Peril
Been There Done That
Glass Glowset (Definitive - check for the grey error)
Carved wooden animals Ashfall integration
Booze for Purists
Hilgya the Seamstress for Wares
Korana's Mods for Wares
Adventurer Supplies
What Rings You Got - Leveled List Version
Leveled Filled Soul Gems
Pillow Mage Manor
Furniture Catalogue
Realistic Repair
Realistic Repair - Add-on (check for Balmora compatibility)
RR Mod Series - Telvanni Lighthouse Tel Branora
Ashfall Bushcrafting for Realistic Repair
The Mananaut's Message
TR Newspapers on Vvardenfell
Simplified Grove of Ben'Abi
Where's Your Uniform
Sheogorad GOTN (RandomPal Version)
Bal Isra and Indarys Manor Overhaul
Update AI Faster (MWSE)
LPFR_Marbles_Resource
Yul Marshee and the Visage of Mzund
Morrowind Crafting 3.1a Full (TR Edition)
Morrowind Trading Cards
Morrowind Trading Cards - MC Patch
Vurt's Corals Redone
Vurt's Corals Redone HD
Provincial Bath Shoppe
Provincial Bath Shoppe - Of Perfumes and Parvenues
Imperial Dragon Scale fix
Ring of Surroundings - 100 Chameleon
Hircine's Ring Prevents Nightly Werewolf Transformations
GH Patches and Replacers
Ingredients Rebalanced
OAAB Scroll Qualities
Mod patches and fixes Compendium
Morrowind Book Edits
Relic Hunter
Broadsheets and Notice Boards Redone
The Mysterious Affair of Sara Shenk
OAAB Pelagiad Interior Overhaul
Investigations at Tel Eurus
SnowPrinceArmorReduxBMA
StriderBurialSimplified
CrownOfUrshilakuUndecoratedUniform
Somewhat Passive Healthy Wildlife (TD)
"""

master = load_master_list('message.txt')

results = []
missing = []

for line in user_mod_list.split('\n'):
    line = line.strip()
    if not line or line.startswith('['):
        continue
    
    # Try exact match
    match = master.get(line.lower())
    if match:
        results.append((int(match[0]), line, match[1]))
    else:
        # Try fuzzy match
        choices = list(master.keys())
        close = get_close_matches(line.lower(), choices, n=1, cutoff=0.7)
        if close:
            match = master[close[0]]
            results.append((int(match[0]), line, match[1]))
        else:
            missing.append(line)

# Sort results by priority
results.sort()

print("SORTED LIST:")
for priority, user_name, master_name in results:
    print(f'"{priority:04}", "{user_name}" (Master: {master_name})')

print("\nMISSING FROM MASTER:")
for name in missing:
    print(name)
