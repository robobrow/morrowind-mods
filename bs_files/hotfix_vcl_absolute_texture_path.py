from pathlib import Path
from datetime import datetime


MESH_PATH = Path(
    r"C:\Games\Morrowind mods\Mods\Vivec Canal Lanterns\meshes\l\light_paper_lantern_vc_R.nif"
)

OLD_PATH = (
    b"c:\\program files (x86)\\steam\\steamapps\\common\\morrowind\\data files"
    b"\\textures\\tx_misc_lantern_paper_vcred.dds"
)

NEW_PATH = (
    b"c:\\games\\.\\.\\.\\.\\.\\.\\.\\steam\\steamapps\\common\\morrowind\\data files"
    b"\\textures\\tx_misc_lantern_paper_vcred.dds"
)


def main() -> int:
    if len(OLD_PATH) != len(NEW_PATH):
        raise ValueError("Replacement path length mismatch; binary patch would be unsafe.")

    if not MESH_PATH.exists():
        raise FileNotFoundError(f"Mesh not found: {MESH_PATH}")

    data = MESH_PATH.read_bytes()
    occurrences = data.count(OLD_PATH)
    if occurrences != 1:
        raise RuntimeError(
            f"Expected exactly 1 old path occurrence in {MESH_PATH}, found {occurrences}."
        )

    backup_path = MESH_PATH.with_suffix(
        MESH_PATH.suffix + f".hotfix_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.bak"
    )
    backup_path.write_bytes(data)

    patched = data.replace(OLD_PATH, NEW_PATH)
    if patched.count(OLD_PATH) != 0:
        raise RuntimeError("Old path still present after patch.")
    if patched.count(NEW_PATH) != 1:
        raise RuntimeError("New path count mismatch after patch.")

    MESH_PATH.write_bytes(patched)
    print(f"Patched: {MESH_PATH}")
    print(f"Backup : {backup_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())