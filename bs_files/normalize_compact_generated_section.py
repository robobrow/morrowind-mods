import re
from pathlib import Path

path = Path(r"C:\Games\Steam\steamapps\common\Morrowind\load_order_tweaked_compact.txt")
text = path.read_text(encoding="utf-8", errors="replace")
lines = text.splitlines()

marker = "=== AUTO-GENERATED PLUGIN ENTRIES (Feb 2026 alignment pass) ==="
start_idx = None
for i, line in enumerate(lines):
    if marker in line:
        start_idx = i
        break

if start_idx is None:
    raise SystemExit("Marker not found; no changes made.")

prefix = lines[:start_idx]
suffix = lines[start_idx:]

noisy_patterns = [
    re.compile(r"^From subagent:", re.IGNORECASE),
    re.compile(r"^Status:\s*", re.IGNORECASE),
    re.compile(r"^\[?(Order|Conflict|Requires)\]?\s*;?\s*$", re.IGNORECASE),
    re.compile(r"^load_order_tweaked_compact\.txt line \d+", re.IGNORECASE),
]

def normalize_requirement_part(part: str) -> str:
    value = part.strip()
    if not value:
        return value

    # Handle patterns like: PATCH "X" REQUIRES "A" "B"
    req_idx = value.upper().find("REQUIRES")
    if req_idx != -1:
        tail = value[req_idx:]
        quoted = re.findall(r'"([^"]+)"', tail)
        if quoted:
            # Common pattern includes subject plugin first, dependencies after
            deps = quoted[1:] if len(quoted) > 1 else quoted
            deps = [d for d in deps if d and d.upper() != "NONE"]
            if deps:
                return ", ".join(deps)

        # Fallback: strip REQUIRES label and cleanup trailing author notes
        value = re.sub(r'^.*?REQUIRES\s*:\s*', '', value, flags=re.IGNORECASE)
        value = re.sub(r'^REQUIRES\s*', '', value, flags=re.IGNORECASE)

    # Remove verbose base-mod installation tails
    value = re.sub(r'\s*--\s*Base mod.*$', '', value, flags=re.IGNORECASE)
    value = re.sub(r'\s*--\s*.*installed.*$', '', value, flags=re.IGNORECASE)
    value = re.sub(r'\s*\(.*?installed.*?\)\s*$', '', value, flags=re.IGNORECASE)
    value = re.sub(r'\s*;?\s*use this variant.*$', '', value, flags=re.IGNORECASE)
    return value.strip()

def normalize_segment(segment: str) -> str:
    segment = segment.strip()
    segment = re.sub(r"^[-*]+\s+", "", segment)
    segment = segment.replace("**", "")
    segment = re.sub(r"\s+", " ", segment)
    segment = segment.replace(" ;", ";").replace(";;", ";")
    segment = segment.strip("; ")
    return segment

def is_noisy(segment: str) -> bool:
    if not segment:
        return True
    if segment in {"+-", "|", "--", "*"}:
        return True
    for pat in noisy_patterns:
        if pat.search(segment):
            return True
    return False

def dedupe_parts(value: str, field: str):
    parts = [normalize_segment(p) for p in value.split(";")]

    if field == "Requirements":
        parts = [normalize_requirement_part(p) for p in parts]

    cleaned = []
    seen = set()
    for part in parts:
        if is_noisy(part):
            continue
        key = re.sub(r"\W+", "", part).lower()
        if not key:
            continue
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(part)

    max_parts = 3
    if field == "Suggested PATCH":
        max_parts = 2
    if field == "ORDER advice":
        max_parts = 2

    cleaned = cleaned[:max_parts]

    # Prefer fully-formed segments over truncated snippets when possible
    if len(cleaned) > 1:
        without_truncated = [p for p in cleaned if not p.endswith("...")]
        if without_truncated:
            cleaned = without_truncated

    if not cleaned:
        if field == "Requirements":
            return "Bloodmoon, Tribunal"
        if field == "Conflicts":
            return "NONE known"
        if field == "Suggested PATCH":
            return "NONE"
        if field == "ORDER advice":
            return "N/A"

    joined = "; ".join(cleaned)
    joined = re.sub(r"\s+", " ", joined).strip()
    return joined

field_prefixes = [
    "- Requirements:",
    "- Conflicts:",
    "- Suggested PATCH:",
    "- ORDER advice:",
]

processed = []
for line in suffix:
    updated = line
    for prefix_field in field_prefixes:
        if line.startswith(prefix_field):
            field_name = prefix_field[2:-1]
            raw_value = line[len(prefix_field):].strip()
            normalized = dedupe_parts(raw_value, field_name)
            updated = f"{prefix_field} {normalized}"
            break
    processed.append(updated)

new_text = "\n".join(prefix + processed) + "\n"
path.write_text(new_text, encoding="utf-8")

print(f"Marker line index: {start_idx + 1}")
print(f"Total lines written: {len(new_text.splitlines())}")
