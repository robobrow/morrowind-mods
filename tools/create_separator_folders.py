
import os

MODS_DIR = r"C:\Games\Morrowind mods\Mods"

SEPARATORS = [
    "CORE & RESOURCES",
    "WORLDSPACE OVERHAUL",
    "ENGINE & PATCHES",
    "EXPANSIONS (SOLSTHEIM)",
    "AUDIO & AMBIENCE",
    "OPTIMIZATION & MESHES",
    "EFFECTS & ANIMATIONS",
    "GAMEPLAY SYSTEMS",
    "CREATURES & CHARACTER",
    "LIGHTING & ATMOSPHERE",
    "HIGH-RES ASSETS",
    "INTERIORS & DUNGEONS",
    "VVARDENFELL - WILDERNESS",
    "VVARDENFELL - VIVEC & BALMORA",
    "VVARDENFELL - NORTH & WEST",
    "ASHLANDS & RED MOUNTAIN",
    "AZURA'S COAST",
    "TELVANNI ISLES",
    "MOURNHOLD & TRIBUNAL",
    "SHEOGORAD & DAGON FEL",
    "GRAPHICS - SHADERS & MGE XE",
    "CHARACTER - APPAREL & FACES",
    "QUESTS & CONTENT",
    "IMMERSION & EXTRAS",
    "FINAL PATCHES & COMPATIBILITY"
]

def create_separator_folders():
    if not os.path.exists(MODS_DIR):
        print(f"Error: Mods directory not found at {MODS_DIR}")
        return

    for sep in SEPARATORS:
        folder_name = f"{sep}_separator"
        # Sanitize folder name just in case (though these look okay for Windows)
        folder_path = os.path.join(MODS_DIR, folder_name)
        
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            # Create an empty meta.ini to make it look like a proper MO2 mod/separator
            with open(os.path.join(folder_path, "meta.ini"), "w") as f:
                f.write("[General]\ncategory=\"-1,\"\n")
            print(f"Created separator: {folder_name}")
        else:
            print(f"Separator already exists: {folder_name}")

if __name__ == "__main__":
    create_separator_folders()
