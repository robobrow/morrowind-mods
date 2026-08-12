#!/usr/bin/env python3
"""Audit Wares + Ashfall + food/entertainment + ingredients/flora load-order cluster."""
from __future__ import annotations

from pathlib import Path

PROFILE = Path(r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado")
LOADORDER = PROFILE / "loadorder.txt"
REPORT = Path(r"c:\Games\Steam\steamapps\common\Morrowind\bs files\WARES_ECOSYSTEM_AUDIT.txt")

WARES_CORE = [
    "Wares-base.esm",
    "Expanded Loot.esm",
    *[
        "Wares_vanilla_random_lists.ESP",
        "Wares_Legacy.esp",
        "Wares_lists_TD.ESP",
        "Wares_lists_OAAB.ESP",
        "Wares_containers.ESP",
        "Wares_traders.ESP",
        "Wares_npcs.ESP",
        "Wares_SHOTN_traders.esp",
        "Wares_SHOTN_containers.esp",
        "Wares_PC_traders.esp",
        "Wares_PC_npcs.esp",
        "Wares_PC_containers.esp",
    ],
]

WARES_AWARE = [
    "Hilgya for Wares.ESP",
    "Clothiers_of_Vvardenfell_Wares.esp",
    "Korana Other Wares.ESP",
    "SpellTomes.esp",
    "SpellTomes for WARES.esp",
    "Rugged Bedroll.ESP",
]

MERCHANT_SAT = [
    "MoreCreatureMerchants.ESP",
    "TravelingMerchants_v2_3 - Luce Edit.esp",
    "more_merchant_gold.ESP",
    "Adventurer Supply 1.0.ESP",
    "Great Service.ESP",
    "Simple Service Refusal BEGONE.esp",
    "Simple Service Refusal BEGONE PTR.esp",
    "Price Balance TR.esp",
]

SURVIVAL_HUB = [
    "Magicka Expanded.ESP",
    "LeechFx - Implementations.ESP",
    "Ashfall.esp",
    "(AshFall) Axe Additions.ESP",
    "Clean_Bread and Water for Ashfall.esp",
    "Maar_gar_ashfall_addon.ESP",
    "TeaMod_2.1.esp",
    "TeaMod_2.1 - Script Fix.esp",
    "TeaMod_TeaGiving.esp",
    "Tea Merchants.ESP",
    "Improved Inns Expanded.esp",
    "Entertainers Expanded.esp",
    "Sea Dog Tavern.esp",
    "Drunk in Morrowind.ESP",
    "BardicInspiration.esp",
    "Replica Crafters MWSE.ESP",
    "UltimateFishing.esp",
    "GardeningandFarming.esp",
    "Yurt Crafting.ESP",
    "Realistic_Repair_Optional.ESP",
    "Bushcrafting for Realistic Repair.ESP",
    "EasyBakeryDistilleryandWinery.ESP",
    "Taddeus_Foods_of_Tamriel.ESP",
    "Expanded Loot - Food and Dishes.ESP",
    "Expanded Loot - Food and Dishes - TR Implementation.ESP",
    "Secret Recipes.esp",
    "It's Just Rum!!.ESP",
    "LordOfSkooma.ESP",
    "Booze for Purist.esp",
    "Sig_VintageMorrowind_GOTY.esp",
    "Sig_VintageMorrowind_TR.esp",
    "Diseases Restored.ESP",
    "Plaguebearer.ESP",
    "FloraAndFauna.ESP",
    "mwse_PoisonCrafting.esp",
    "Bigger Enchantment Pools & Constant Effect.ESP",
    "EnchantmentEmporium.esp",
    "Trays Itemized-no cells.ESP",
    "Chalk30-Base.esp",
    "Chalk for Wares.esp",
    "Glow Chalk for Wares.esp",
    "The Imperial Dwemer Society.ESP",
]

INGREDIENTS = [
    "ingredients_rebalanced_balanced.ESP",
    "ingredients_rebalanced_light.ESP",
    "ingredients_rebalanced_light_TR.ESP",
    "Magnificent Soul Gems.ESP",
    "Dwemer_RPG.esp",
    "Perry's Odd Barrel.ESP",
    "Secret_Master_Alchemy.ESP",
]

FLORA_FAUNA = [
    "Flora Glow.esp",
    "Creatures and Critters.ESP",
    "Tamrielwaterlife.esp",
    "Somewhat_Passive_Healthy_Wildlife_TD.esp",
    "Blue Kanet.ESP",
    "Bountiful_Blue_Kanet.ESP",
]

HARD_RULES: list[tuple[str, str, str]] = [
    ("Wares-base.esm", "Wares_traders.ESP", "Wares core"),
    ("Wares_PC_containers.esp", "Hilgya for Wares.ESP", "Wares-aware"),
    ("Korana Other Wares.ESP", "SpellTomes for WARES.esp", "Wares-aware"),
    ("Ashfall.esp", "TeaMod_2.1.esp", "tea after Ashfall"),
    ("Ashfall.esp", "Taddeus_Foods_of_Tamriel.ESP", "food hub"),
    ("EasyBakeryDistilleryandWinery.ESP", "Taddeus_Foods_of_Tamriel.ESP", "mlox bakery"),
    ("Improved Inns Expanded.esp", "Entertainers Expanded.esp", "tavern hub"),
    ("Entertainers Expanded.esp", "BardicInspiration.esp", "tavern hub"),
    ("Entertainers Expanded.esp", "Sea Dog Tavern.esp", "tavern hub"),
    ("Taddeus_Foods_of_Tamriel.ESP", "Expanded Loot - Food and Dishes.ESP", "Expanded Loot"),
    ("Chalk30-Base.esp", "Chalk for Wares.esp", "Chalk"),
    ("Chalk for Wares.esp", "Glow Chalk for Wares.esp", "Chalk"),
    ("Flora Glow.esp", "Creatures and Critters.ESP", "flora/fauna"),
    ("The Imperial Dwemer Society.ESP", "ingredients_rebalanced_balanced.ESP", "ingredients after hub"),
]

PLUGINLESS_LEFT = [
    "Interop for Ashfall and Stuporstar's Tea Mod (MWSE)",
    "Tamriel Teas for Ashfall (MWSE)",
    "Blue Kanet Tea (MWSE)",
    "Graphic Herbalism (meshes/MWSE)",
    "Ingredients Mesh Replacer (meshes only)",
]


def load_plugins(path: Path) -> list[str]:
    out: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def idx_map(plugins: list[str]) -> dict[str, int]:
    return {p.lower(): i for i, p in enumerate(plugins)}


def check_contiguous(name: str, block: list[str], plugins: list[str], idx: dict[str, int]) -> tuple[bool, str]:
    present = [p for p in block if p in plugins]
    if len(present) < 2:
        return True, f"{name}: only {len(present)} present"
    positions = [idx[p.lower()] for p in present]
    span = max(positions) - min(positions) + 1
    ok = span == len(present)
    msg = f"{name}: {len(present)} plugins, span={span}, contiguous={'yes' if ok else 'NO'}"
    return ok, msg


def main() -> int:
    plugins = load_plugins(LOADORDER)
    idx = idx_map(plugins)
    lines: list[str] = ["=== WARES / SURVIVAL / INGREDIENTS ECOSYSTEM AUDIT ===", ""]
    fails = 0

    for before, after, src in HARD_RULES:
        bi = idx.get(before.lower())
        ai = idx.get(after.lower())
        if bi is None or ai is None:
            lines.append(f"SKIP ({src}): missing {before} or {after}")
            continue
        if bi < ai:
            lines.append(f"OK HARD ({src}): {before} #{bi+1} < {after} #{ai+1}")
        else:
            fails += 1
            lines.append(f"FAIL HARD ({src}): {before} #{bi+1} should be BEFORE {after} #{ai+1}")

    lines.append("")
    for label, block in [
        ("Wares implementation", WARES_CORE[2:]),
        ("Wares-aware addons", WARES_AWARE),
        ("Merchant satellites", MERCHANT_SAT),
        ("Survival / MWSE hub", SURVIVAL_HUB),
        ("Ingredients / alchemy", INGREDIENTS),
    ]:
        ok, msg = check_contiguous(label, block, plugins, idx)
        if not ok:
            fails += 1
        lines.append(("OK " if ok else "FAIL ") + msg)

    lines.append("")
    lines.append("--- KEY POSITIONS ---")
    for p in WARES_AWARE + ["Ashfall.esp", "TeaMod_2.1.esp", "Taddeus_Foods_of_Tamriel.ESP", "Flora Glow.esp"]:
        if p.lower() in idx:
            lines.append(f"  #{idx[p.lower()]+1} {p}")

    lines.append("")
    lines.append("--- PLUGINLESS (left pane only, no ESP) ---")
    for note in PLUGINLESS_LEFT:
        lines.append(f"  {note}")

    lines.append("")
    lines.append(f"SUMMARY: {fails} FAIL")
    text = "\n".join(lines) + "\n"
    print(text)
    REPORT.write_text(text, encoding="utf-8")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
