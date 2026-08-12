#!/usr/bin/env python3
"""Audit Kado patch ESP TES3 headers / record packing."""
from __future__ import annotations

import struct
import sys
from pathlib import Path

MODS = Path(r"C:\Games\Morrowind mods\Mods")
SKIP_NAMES = {
    "bustling vivec.esp",
    "suran fix - white suran version.esp",
}


def walk_subs(buf: bytes) -> list[tuple[bytes, bytes]]:
    out: list[tuple[bytes, bytes]] = []
    pos = 0
    while pos + 8 <= len(buf):
        sub = buf[pos : pos + 4]
        sz = struct.unpack_from("<I", buf, pos + 4)[0]
        if pos + 8 + sz > len(buf):
            raise ValueError(f"sub {sub!r} overflows at {pos}")
        payload = buf[pos + 8 : pos + 8 + sz]
        out.append((sub, payload))
        pos += 8 + sz
    if pos != len(buf):
        raise ValueError(f"leftover {len(buf) - pos} after subparse")
    return out


def check(path: Path):
    issues: list[str] = []
    data = path.read_bytes()
    if data[:4] != b"TES3":
        return ["NOT TES3"], {}, {}
    if len(data) < 16:
        return ["too short"], {}, {}

    hdr_size = struct.unpack_from("<I", data, 4)[0]
    unk1 = struct.unpack_from("<I", data, 8)[0]
    unk2 = struct.unpack_from("<I", data, 12)[0]
    if unk1 != 0 or unk2 != 0:
        issues.append(f"TES3 trailing dwords not zero: {unk1},{unk2}")
    if 16 + hdr_size > len(data):
        return [f"header size {hdr_size} exceeds file"], {}, {}

    header = data[16 : 16 + hdr_size]
    try:
        hsubs = walk_subs(header)
    except ValueError as e:
        return [f"header parse: {e}"], {}, {}

    hedr: bytes | None = None
    masters: list[dict] = []
    for sub, payload in hsubs:
        if sub == b"HEDR":
            hedr = payload
            if len(payload) != 300:
                issues.append(f"HEDR payload {len(payload)} != 300")
        elif sub == b"MAST":
            name = payload.split(b"\x00")[0].decode("latin-1", "replace")
            masters.append({"name": name, "data": None})
        elif sub == b"DATA":
            if not masters:
                issues.append("DATA without preceding MAST")
            else:
                if len(payload) != 8:
                    issues.append(
                        f"DATA len {len(payload)} != 8 for {masters[-1]['name']}"
                    )
                masters[-1]["data"] = payload
        else:
            issues.append(f"unexpected header sub {sub!r}")

    info: dict = {}
    nrec = -1
    if hedr is None:
        issues.append("missing HEDR")
    else:
        ver = struct.unpack_from("<f", hedr, 0)[0]
        is_master = struct.unpack_from("<I", hedr, 4)[0]
        author = hedr[8:40].split(b"\x00")[0].decode("latin-1", "replace")
        desc = hedr[40:296].split(b"\x00")[0].decode("latin-1", "replace")
        nrec = struct.unpack_from("<I", hedr, 296)[0]
        if abs(ver - 1.3) > 0.001:
            if abs(ver - 1.2) < 0.001:
                issues.append("version 1.2 (prefer 1.3 for Kado patches)")
            else:
                issues.append(f"bad version {ver} (want 1.3)")
        if is_master != 0:
            issues.append(f"Is_Master={is_master} (plugin should be 0)")
        # author/desc should be clean printable
        for label, text in (("author", author), ("desc", desc)):
            if any(ord(c) < 32 and c not in "\t\n\r" for c in text):
                issues.append(f"{label} has control chars (possible HEDR garbage)")
        info = {
            "ver": round(ver, 3),
            "author": author,
            "desc": desc[:120],
            "nrec": nrec,
            "masters": [m["name"] for m in masters],
            "data_zeros": sum(1 for m in masters if m["data"] == b"\x00" * 8),
            "data_nonzero": sum(
                1 for m in masters if m["data"] and m["data"] != b"\x00" * 8
            ),
        }
        if any(m["data"] is None for m in masters):
            issues.append("MAST without paired DATA")

    pos = 16 + hdr_size
    body_n = 0
    body_types: dict[str, int] = {}
    while pos + 16 <= len(data):
        rtype = data[pos : pos + 4]
        rlen = struct.unpack_from("<I", data, pos + 4)[0]
        pad = struct.unpack_from("<I", data, pos + 8)[0]
        rname = rtype.decode("latin-1", "replace")
        if pad != 0:
            issues.append(f"{rname} record unknown dword != 0 ({pad})")
        body = data[pos + 16 : pos + 16 + rlen]
        if len(body) != rlen:
            issues.append(f"{rname} truncated body")
            break
        try:
            walk_subs(body)
        except ValueError as e:
            issues.append(f"{rname} body: {e}")
        body_types[rname] = body_types.get(rname, 0) + 1
        body_n += 1
        pos += 16 + rlen

    if pos != len(data):
        issues.append(f"trailing bytes after records: {len(data) - pos}")
    if hedr is not None and nrec != body_n:
        issues.append(f"N_Records HEDR={nrec} vs body count={body_n}")

    return issues, info, body_types


def main() -> int:
    rows = []
    for folder in sorted(MODS.iterdir()):
        if not folder.is_dir() or not folder.name.startswith("Kado"):
            continue
        for esp in folder.rglob("*.[eE][sS][pP]"):
            if esp.name.lower() in SKIP_NAMES:
                rows.append((folder.name, esp.name, ["SKIPPED"], {}, {}))
                continue
            issues, info, types = check(esp)
            rows.append((folder.name, esp.name, issues, info, types))

    print("=" * 72)
    print("KADO PATCH TES3 HEADER / FORMAT AUDIT")
    print("=" * 72)
    ok = warn = bad = skip = 0
    for folder, name, issues, info, types in rows:
        if issues == ["SKIPPED"]:
            skip += 1
            print(f"\n[SKIP] {name} ({folder})")
            continue
        soft_kw = ("prefer 1.3",)
        hard = [i for i in issues if not any(k in i for k in soft_kw)]
        soft = [i for i in issues if i not in hard]
        if hard:
            status = "FAIL"
            bad += 1
        elif soft:
            status = "WARN"
            warn += 1
        else:
            status = "OK"
            ok += 1
        print(f"\n[{status}] {name}")
        print(f"  folder: {folder}")
        if info:
            print(
                f"  ver={info.get('ver')} author={info.get('author')!r} "
                f"N_Records={info.get('nrec')}"
            )
            print(f"  masters={info.get('masters')}")
            print(
                f"  master DATA: nonzero={info.get('data_nonzero')} "
                f"zero={info.get('data_zeros')}"
            )
            print(f"  desc={info.get('desc')!r}")
            print(f"  body={types}")
        for i in issues:
            print(f"  ! {i}")

    print(f"\n--- summary: OK={ok} WARN={warn} FAIL={bad} SKIP={skip} ---")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
