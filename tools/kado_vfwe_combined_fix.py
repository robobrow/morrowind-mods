#!/usr/bin/env python3
"""Combine VFWE key/definition fixes + merged_objects_fix into Kado plugins.

Writes two plugins:

1) Kado VFWE Key Definitions.esm
   (mod folder: Kado VFWE Key Definitions (before Merge))
   - MISC _MD_MageKey + key_vivec_jeweller only
   - Load BEFORE Vanilla friendly wearables expansion.esm
     so VFWE.esm's jeweller NPC does not warn at ESM load.

2) Kado VFWE MD Magekey… Merged Objects Fix.ESP
   - merged_objects_fix NPC/ACTI stack + jeweller graft + key MISC
   - Records ordered MISC → other → NPC_ (MISC before any NPC that
     references the keys — fixes startup \"Item not found on …\" from
     this ESP itself)
   - Load AFTER Merged Objects.esp; exclude from TES3Merge.

Sources:
  - VFWE_MD_Magekey_Definition_Fix.ESP
  - VFWE_key_vivec_jeweller_Definition_Fix.ESP
  - VFWE_merged_objects_fix.ESP
  - Vanilla friendly wearables expansion.esm (rp_vivec_jeweller graft)

Rebuild:
  python tools/kado_vfwe_combined_fix.py
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")

# Standalone definition-fix ESPs were combined into the Kado outputs and may
# no longer exist on disk. Prefer them when present; otherwise synthesize MISC.
MD_KEY = MODS / "VFWE_MD_Magekey_Definition_Fix" / "VFWE_MD_Magekey_Definition_Fix.ESP"
JEW_KEY = (
    MODS
    / "VFWE_key_vivec_jeweller_Definition_Fix"
    / "VFWE_key_vivec_jeweller_Definition_Fix.ESP"
)
MERGED_FIX = (
    MODS
    / "Vanilla friendly wearables expansion"
    / "optional"
    / "VFWE_merged_objects_fix.ESP"
)
MERGED_FIX_ROOT = (
    MODS / "Vanilla friendly wearables expansion" / "VFWE_merged_objects_fix.ESP"
)
VFWE_ESM = (
    MODS / "Vanilla friendly wearables expansion" / "Vanilla friendly wearables expansion.esm"
)

# Existing Kado outputs (used as fallback NPC/ACTI source if needed)
EXISTING_FIX_ESP = (
    MODS
    / "Kado VFWE MD Magekey Definition Jeweller Definition Merged Objects Fix"
    / "Kado VFWE MD Magekey Definition Jeweller Definition Merged Objects Fix.ESP"
)

OUT_DIR = MODS / (
    "Kado VFWE MD Magekey Definition Jeweller Definition Merged Objects Fix"
)
PATCH_ESP = (
    "Kado VFWE MD Magekey Definition Jeweller Definition Merged Objects Fix.ESP"
)

KEY_ESM_DIR = MODS / "Kado VFWE Key Definitions (before Merge)"
KEY_ESM = "Kado VFWE Key Definitions.esm"

AUTHOR = "Kado"
DESC_ESP = (
    "Combines VFWE_MD_Magekey_Definition_Fix + "
    "VFWE_key_vivec_jeweller_Definition_Fix + "
    "VFWE_merged_objects_fix + jeweller inventory graft. "
    "MISC before NPC. Load after Merged Objects.esp."
)
DESC_ESM = (
    "Defines VFWE orphan keys (_MD_MageKey, key_vivec_jeweller) "
    "before VFWE.esm so startup inventory warnings do not fire. "
    "Load before Vanilla friendly wearables expansion.esm."
)

MASTERS_ESP = [
    "Morrowind.esm",
    "Tribunal.esm",
    "Bloodmoon.esm",
    "Tamriel_Data.esm",
    "OAAB_Data.esm",
    "Vanilla friendly wearables expansion.esm",
]
MASTERS_ESM = [
    "Morrowind.esm",
    "Tribunal.esm",
    "Bloodmoon.esm",
]


def iter_records(data: bytes):
    if data[:4] != b"TES3":
        raise ValueError("Not a TES3 plugin")
    hdr_size = struct.unpack_from("<I", data, 4)[0]
    pos = 16 + hdr_size
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rlen = struct.unpack_from("<I", data, pos + 4)[0]
        rflags = struct.unpack_from("<I", data, pos + 12)[0]
        body = data[pos + 16 : pos + 16 + rlen]
        if len(body) != rlen:
            break
        yield rtype, rflags, body
        pos += 16 + rlen


def record_id(body: bytes) -> str | None:
    pos = 0
    while pos + 8 <= len(body):
        sub = body[pos : pos + 4]
        sz = struct.unpack_from("<I", body, pos + 4)[0] or 1
        if sub == b"NAME":
            return body[pos + 8 : pos + 8 + sz].split(b"\x00")[0].decode(
                "latin-1", "replace"
            )
        pos += 8 + sz
    return None


def subrecord(stype: bytes, payload: bytes) -> bytes:
    return stype + struct.pack("<I", len(payload)) + payload


def make_key_misc(object_id: str, *, display_name: str = "Standard Key") -> bytes:
    """Vanilla-shaped key MISC with null-terminated NAME (required by engine)."""
    name = object_id.encode("latin-1") + b"\x00"
    body = b""
    body += subrecord(b"NAME", name)
    body += subrecord(b"MODL", b"m\\Key_Standard_01.NIF\x00")
    body += subrecord(b"FNAM", display_name.encode("latin-1") + b"\x00")
    # weight 0.0, value 300, Key_For_Lock = No
    body += subrecord(b"MCDT", struct.pack("<fIi", 0.0, 300, 0))
    body += subrecord(b"ITEX", b"m\\Tx_key_standard_01.tga\x00")
    return body


def ensure_name_null_terminated(body: bytes) -> bytes:
    """Rewrite NAME so size includes a trailing NUL (TES3 ID convention)."""
    pos = 0
    out = bytearray()
    fixed = False
    while pos + 8 <= len(body):
        sub = body[pos : pos + 4]
        old_sz = struct.unpack_from("<I", body, pos + 4)[0] or 1
        payload = body[pos + 8 : pos + 8 + old_sz]
        if sub == b"NAME" and not fixed:
            text = payload.split(b"\x00")[0]
            payload = text + b"\x00"
            fixed = True
        out += sub + struct.pack("<I", len(payload)) + payload
        pos += 8 + old_sz
    return bytes(out)


def put_misc(
    into: dict[tuple[bytes, str], tuple[bytes, int, bytes]], object_id: str
) -> None:
    body = ensure_name_null_terminated(make_key_misc(object_id))
    into[(b"MISC", object_id.lower())] = (b"MISC", 0, body)


def build_hedr(
    author: str, description: str, n_records: int, *, is_master: bool
) -> bytes:
    file_type = 1 if is_master else 0
    payload = struct.pack("<fI", 1.3, file_type)
    payload += author.encode("latin-1")[:31].ljust(32, b"\x00")
    payload += description.encode("latin-1")[:255].ljust(256, b"\x00")
    payload += struct.pack("<I", n_records)
    if len(payload) != 300:
        raise RuntimeError(f"HEDR payload size {len(payload)} != 300")
    return b"HEDR" + struct.pack("<I", 300) + payload


def parse_master_sizes(plugin: Path) -> dict[str, bytes]:
    data = plugin.read_bytes()
    hdr_size = struct.unpack_from("<I", data, 4)[0]
    header = data[16 : 16 + hdr_size]
    sizes: dict[str, bytes] = {}
    pos = 0
    last_mast: str | None = None
    while pos + 8 <= len(header):
        sub = header[pos : pos + 4]
        sz = struct.unpack_from("<I", header, pos + 4)[0] or 1
        payload = header[pos + 8 : pos + 8 + sz]
        if sub == b"MAST":
            last_mast = payload.split(b"\x00")[0].decode("latin-1")
        elif sub == b"DATA" and last_mast is not None:
            sizes[last_mast] = payload[:8].ljust(8, b"\x00")
            last_mast = None
        pos += 8 + sz
    return sizes


def master_file_size(name: str) -> bytes:
    """8-byte little-endian size for MAST DATA (TES3 convention)."""
    # Prefer Data Files copies; fall back to known MW/TR/BM sizes if missing.
    candidates = [
        Path(r"C:\Games\Steam\steamapps\common\Morrowind\Data Files") / name,
    ]
    for c in candidates:
        if c.is_file():
            return struct.pack("<Q", c.stat().st_size)
    # Fallback zeros — Mash may complain; prefer real sizes.
    return b"\x00" * 8


def build_header(
    masters: list[str],
    n_records: int,
    master_sizes: dict[str, bytes],
    *,
    description: str,
    is_master: bool,
) -> bytes:
    out = build_hedr(AUTHOR, description, n_records, is_master=is_master)
    for name in masters:
        mb = name.encode("latin-1") + b"\x00"
        out += b"MAST" + struct.pack("<I", len(mb)) + mb
        data8 = master_sizes.get(name) or master_file_size(name)
        out += b"DATA" + struct.pack("<I", 8) + data8
    return out


def write_plugin(
    path: Path,
    masters: list[str],
    records: list[tuple[bytes, int, bytes]],
    *,
    description: str,
    is_master: bool,
    master_sizes: dict[str, bytes],
) -> None:
    header = build_header(
        masters,
        n_records=len(records),
        master_sizes=master_sizes,
        description=description,
        is_master=is_master,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        f.write(b"TES3")
        f.write(struct.pack("<I", len(header)))
        f.write(struct.pack("<I", 0))
        f.write(struct.pack("<I", 0))
        f.write(header)
        for rtype, rflags, body in records:
            f.write(rtype)
            f.write(struct.pack("<I", len(body)))
            f.write(struct.pack("<I", 0))
            f.write(struct.pack("<I", rflags))
            f.write(body)


def collect_from(
    path: Path, into: dict[tuple[bytes, str], tuple[bytes, int, bytes]]
) -> int:
    data = path.read_bytes()
    n = 0
    for rtype, rflags, body in iter_records(data):
        rid = record_id(body) or f"__anon_{n}"
        if rtype == b"MISC":
            body = ensure_name_null_terminated(body)
        into[(rtype, rid.lower())] = (rtype, rflags, body)
        n += 1
    return n


def sort_records(
    records: dict[tuple[bytes, str], tuple[bytes, int, bytes]]
) -> list[tuple[bytes, int, bytes]]:
    """MISC first so inventory refs resolve; then non-NPC; then NPC_."""

    def rank(item: tuple[tuple[bytes, str], tuple[bytes, int, bytes]]) -> tuple:
        (rtype, rid), _ = item
        if rtype == b"MISC":
            group = 0
        elif rtype == b"NPC_":
            group = 2
        else:
            group = 1
        return (group, rid)

    return [v for _, v in sorted(records.items(), key=rank)]


def verify_misc_name(body: bytes, expect_id: str) -> None:
    pos = 0
    while pos + 8 <= len(body):
        sub = body[pos : pos + 4]
        sz = struct.unpack_from("<I", body, pos + 4)[0] or 1
        payload = body[pos + 8 : pos + 8 + sz]
        if sub == b"NAME":
            if not payload.endswith(b"\x00"):
                raise RuntimeError(f"{expect_id}: NAME missing NUL")
            got = payload.split(b"\x00")[0].decode("latin-1", "replace")
            if got != expect_id:
                raise RuntimeError(f"NAME {got!r} != {expect_id!r}")
            if sz != len(expect_id) + 1:
                raise RuntimeError(
                    f"{expect_id}: NAME size {sz} != {len(expect_id) + 1}"
                )
            return
        pos += 8 + sz
    raise RuntimeError(f"{expect_id}: no NAME subrecord")


def main() -> int:
    merged_src = MERGED_FIX if MERGED_FIX.is_file() else MERGED_FIX_ROOT
    if not merged_src.is_file():
        print(f"Missing: {merged_src}")
        return 1
    if not VFWE_ESM.is_file():
        print(f"Missing: {VFWE_ESM}")
        return 1

    # --- Key Definitions ESM (MISC only, early) ---
    key_recs: dict[tuple[bytes, str], tuple[bytes, int, bytes]] = {}
    if MD_KEY.is_file():
        collect_from(MD_KEY, key_recs)
    else:
        print(f"NOTE: {MD_KEY.name} missing — synthesizing _MD_MageKey MISC")
    if JEW_KEY.is_file():
        collect_from(JEW_KEY, key_recs)
    else:
        print(f"NOTE: {JEW_KEY.name} missing — synthesizing key_vivec_jeweller MISC")
    # Always force clean synthesized keys (fixes missing NUL on older builds)
    put_misc(key_recs, "_MD_MageKey")
    put_misc(key_recs, "key_vivec_jeweller")

    key_ordered = sort_records(key_recs)
    esm_sizes = {m: master_file_size(m) for m in MASTERS_ESM}
    key_path = KEY_ESM_DIR / KEY_ESM
    write_plugin(
        key_path,
        MASTERS_ESM,
        key_ordered,
        description=DESC_ESM,
        is_master=True,
        master_sizes=esm_sizes,
    )
    print(f"Wrote {key_path} ({key_path.stat().st_size} bytes, {len(key_ordered)} records)")

    (KEY_ESM_DIR / "README.txt").write_text(
        f"{KEY_ESM_DIR.name}\n"
        "========================================\n\n"
        "Defines orphan VFWE keys so VFWE.esm does not warn at load:\n"
        "  - _MD_MageKey\n"
        "  - key_vivec_jeweller\n\n"
        "MISC NAME fields are null-terminated (engine requires this).\n"
        "Load BEFORE Vanilla friendly wearables expansion.esm (ESM block).\n"
        "Keep the post-merge Kado VFWE … Merged Objects Fix.ESP after Merged Objects.\n\n"
        "Rebuild: python tools/kado_vfwe_combined_fix.py\n",
        encoding="utf-8",
    )
    meta = KEY_ESM_DIR / "meta.ini"
    if not meta.exists():
        meta.write_text(
            "[General]\n"
            "gameName=Morrowind\n"
            "modid=0\n"
            "version=d2026.7.31\n"
            "newestVersion=\n"
            "category=0\n"
            "nexusFileStatus=1\n"
            "repository=Local\n",
            encoding="utf-8",
        )

    # --- Combined post-merge ESP ---
    records: dict[tuple[bytes, str], tuple[bytes, int, bytes]] = {}
    n_merged = collect_from(merged_src, records)
    n_md = collect_from(MD_KEY, records) if MD_KEY.is_file() else 0
    n_jew = collect_from(JEW_KEY, records) if JEW_KEY.is_file() else 0
    n_existing = 0
    if (n_md == 0 or n_jew == 0) and EXISTING_FIX_ESP.is_file():
        n_existing = collect_from(EXISTING_FIX_ESP, records)
        print(f"NOTE: seeded {n_existing} records from existing Kado fix ESP")

    put_misc(records, "_MD_MageKey")
    put_misc(records, "key_vivec_jeweller")

    jew_added = False
    for rtype, rflags, body in iter_records(VFWE_ESM.read_bytes()):
        if rtype != b"NPC_":
            continue
        rid = record_id(body)
        if rid and rid.lower() == "rp_vivec_jeweller":
            records[(b"NPC_", "rp_vivec_jeweller")] = (rtype, rflags, body)
            jew_added = True
            break
    if not jew_added:
        print("WARNING: rp_vivec_jeweller not found in VFWE.esm")

    ordered = sort_records(records)
    master_sizes = parse_master_sizes(merged_src)
    for m in MASTERS_ESP:
        master_sizes.setdefault(m, master_file_size(m))

    out_path = OUT_DIR / PATCH_ESP
    write_plugin(
        out_path,
        MASTERS_ESP,
        ordered,
        description=DESC_ESP,
        is_master=False,
        master_sizes=master_sizes,
    )

    (OUT_DIR / "README.txt").write_text(
        f"{OUT_DIR.name}\n"
        "========================================\n\n"
        "Combines:\n"
        "  - VFWE_MD_Magekey_Definition_Fix.ESP (or synthesized MISC)\n"
        "  - VFWE_key_vivec_jeweller_Definition_Fix.ESP (or synthesized MISC)\n"
        "  - VFWE_merged_objects_fix.ESP\n"
        "  - rp_vivec_jeweller inventory graft from VFWE.esm\n\n"
        "Record order: MISC → other → NPC_ (keys defined before inventories).\n"
        "MISC NAME fields are null-terminated (fixes Item-not-found warnings).\n"
        "Load AFTER Merged Objects.esp. Keep excluded from TES3Merge.\n"
        "Also enable Kado VFWE Key Definitions.esm BEFORE VFWE.esm\n"
        "(mod folder: Kado VFWE Key Definitions (before Merge)).\n"
        "Disable the standalone definition-fix ESPs when using this.\n\n"
        f"Rebuild: python tools/kado_vfwe_combined_fix.py\n"
        f"Records: {len(ordered)} "
        f"(merged_fix source {n_merged}, md {n_md}, jew misc {n_jew}, "
        f"existing seed {n_existing}, jeweller graft {jew_added})\n",
        encoding="utf-8",
    )

    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes, {len(ordered)} records)")

    seen_misc = set()
    for rtype, _, body in ordered:
        rid = (record_id(body) or "").lower()
        if rtype == b"MISC":
            seen_misc.add(rid)
            if rid in ("_md_magekey", "key_vivec_jeweller"):
                verify_misc_name(body, record_id(body) or rid)
        if rtype == b"NPC_" and rid == "trebonius artorius":
            if "_md_magekey" not in seen_misc:
                print("ERROR: trebonius before _MD_MageKey MISC")
                return 1
        if rtype == b"NPC_" and rid == "rp_vivec_jeweller":
            if "key_vivec_jeweller" not in seen_misc:
                print("ERROR: jeweller before key_vivec_jeweller MISC")
                return 1
    for rtype, _, body in key_ordered:
        if rtype == b"MISC":
            verify_misc_name(body, record_id(body) or "?")
    print("Record order OK (MISC before key NPCs); NAME NULs OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
