"""
Build load_order_tweaked_compact.txt entries for undocumented plugins.

Strategy:
1. Load all undocumented plugin names from _undocumented_plugins.txt
2. Scan all analysis .txt files for mentions of each plugin
3. Scan mlox_user_suggested.txt for ORDER/REQUIRES/CONFLICT/NOTE rules
4. Scan nexus_id_database.txt for Nexus IDs
5. Scan modlist_working.txt for section context
6. Scan MO2 mod folders for readmes
7. Generate compact entries in the standard format
"""

import os
import re
import glob
from pathlib import Path
from collections import defaultdict

MORROWIND = r"C:\Games\Steam\steamapps\common\Morrowind"
MO2_MODS = r"C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\mods"
MODS_FOLDER = r"C:\Games\Morrowind mods\Mods"
BS_FILES = os.path.join(MORROWIND, "bs_files")

def load_undocumented():
    path = os.path.join(BS_FILES, "_undocumented_plugins.txt")
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def load_text_file(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except:
        return ""

def scan_analysis_files():
    """Load all analysis txt files into memory."""
    files = {}
    # Workspace root analysis files
    for f in glob.glob(os.path.join(MORROWIND, "*.txt")):
        name = os.path.basename(f)
        if name in ("modlist_working.txt", "modlist.txt", "load_order_tweaked_compact.txt"):
            continue
        files[name] = load_text_file(f)
    # bs_files analysis files
    for f in glob.glob(os.path.join(BS_FILES, "*.txt")):
        name = "bs_files/" + os.path.basename(f)
        if "_undocumented_plugins" in name:
            continue
        files[name] = load_text_file(f)
    return files

def build_nexus_map():
    """Map mod names to Nexus IDs from nexus_id_database.txt."""
    ndb_path = os.path.join(MORROWIND, "nexus_id_database.txt")
    content = load_text_file(ndb_path)
    nexus_map = {}
    for m in re.finditer(r'"(\d+|\?\?)","([^"]+)"', content):
        nid, name = m.group(1), m.group(2)
        nexus_map[name.lower()] = nid
    return nexus_map

def build_mlox_data():
    """Extract ORDER, REQUIRES, CONFLICT, NOTE rules from mlox_user_suggested.txt AND mlox_base.txt."""
    rules = defaultdict(lambda: {"orders": [], "requires": [], "conflicts": [], "notes": []})
    
    for fname in ("mlox_user_suggested.txt", "mlox_base.txt"):
        mlox_path = os.path.join(MORROWIND, fname)
        content = load_text_file(mlox_path)
        if not content:
            continue
        lines = content.splitlines()
        
        for line in lines:
            line_s = line.strip()
            # Skip comments
            if line_s.startswith(";") or line_s.startswith("#"):
                continue
            
            if line_s.startswith("ORDER:"):
                m = re.match(r'ORDER:\s+(.+\.es[pm])\s+BEFORE\s+(.+\.es[pm])', line_s, re.IGNORECASE)
                if m:
                    p1, p2 = m.group(1).strip(), m.group(2).strip()
                    if len(rules[p1.lower()]["orders"]) < 3:
                        rules[p1.lower()]["orders"].append(f"Load BEFORE {p2}")
                    if len(rules[p2.lower()]["orders"]) < 3:
                        rules[p2.lower()]["orders"].append(f"Load AFTER {p1}")
            elif line_s.startswith("CONFLICT:"):
                parts = re.findall(r'[\w\-\' ]+\.es[pm]', line_s, re.IGNORECASE)
                for p in parts:
                    others = [x.strip() for x in parts if x.strip().lower() != p.strip().lower()]
                    for o in others:
                        if len(rules[p.strip().lower()]["conflicts"]) < 3:
                            rules[p.strip().lower()]["conflicts"].append(f"Conflicts with {o}")
    
    return rules

def find_plugin_in_analyses(plugin_name, analysis_files):
    """Search all analysis files for mentions of a plugin. Return only the matched line (no context bleed)."""
    results = []
    base_name = os.path.splitext(plugin_name)[0]
    patterns = [re.escape(plugin_name)]
    if "_" in base_name:
        patterns.append(re.escape(base_name))
    # "base name with spaces" only if different
    spaced = base_name.replace("_", " ")
    if spaced != base_name:
        patterns.append(re.escape(spaced))
    
    combined = "|".join(patterns)
    regex = re.compile(combined, re.IGNORECASE)
    
    for fname, content in analysis_files.items():
        lines = content.splitlines()
        snippets = set()
        for i, line in enumerate(lines):
            if regex.search(line):
                cleaned = line.strip()
                # Skip empty, very short, or very long lines
                if len(cleaned) < 5 or len(cleaned) > 250:
                    continue
                # Skip lines that are just the plugin name alone
                if cleaned.lower().replace("_", " ") == base_name.lower().replace("_", " "):
                    continue
                snippets.add(cleaned)
        if snippets:
            results.append({
                "file": fname,
                "match_count": len(snippets),
                "snippets": list(snippets)[:12]
            })
    return results

def find_readme_info(plugin_name):
    """Try to find readme info from mod folders."""
    base_name = os.path.splitext(plugin_name)[0]
    search_terms = [base_name, base_name.replace("_", " "), base_name.replace("_", "")]
    
    info = {}
    # Search MO2 mods folder
    if os.path.isdir(MO2_MODS):
        for mod_dir in os.listdir(MO2_MODS):
            mod_path = os.path.join(MO2_MODS, mod_dir)
            if not os.path.isdir(mod_path):
                continue
            # Check if any search term matches mod dir name
            dir_lower = mod_dir.lower()
            for term in search_terms:
                if term.lower() in dir_lower or dir_lower in term.lower():
                    # Found a candidate - look for readmes
                    for rf in os.listdir(mod_path):
                        if rf.lower().startswith("readme") or rf.lower().endswith(".txt"):
                            readme_path = os.path.join(mod_path, rf)
                            if os.path.isfile(readme_path) and os.path.getsize(readme_path) < 100000:
                                content = load_text_file(readme_path)
                                if content:
                                    info["readme_source"] = f"{mod_dir}/{rf}"
                                    # Extract key info
                                    for kw in ["requires", "requirement", "conflict", "compatible", "load order", "install"]:
                                        for line in content.splitlines():
                                            if kw in line.lower() and len(line) < 200:
                                                if "readme_lines" not in info:
                                                    info["readme_lines"] = []
                                                info["readme_lines"].append(line.strip())
                    break
    return info

def _strip_label(text):
    """Remove leading field-label prefixes (e.g. '- Requirements:', 'Conflicts:') from a snippet."""
    text = text.strip()
    # Remove leading bullet/dash
    text = re.sub(r'^[-*•✓✗✅⚠️►→]+\s*', '', text)
    # Remove leading field labels
    text = re.sub(r'^(Requirements?|Conflicts?|Suggested PATCH|ORDER advice|Notes?|Patches?|PATCH|Status|LOAD ORDER|Load Order)\s*:\s*', '', text, flags=re.IGNORECASE)
    # Remove doubled labels after stripping
    text = re.sub(r'^[-*•]+\s*', '', text)
    text = re.sub(r'^(Requirements?|Conflicts?|Patches?)\s*:\s*', '', text, flags=re.IGNORECASE)
    return text.strip()

def _is_noise(text):
    """Return True if a snippet is noise (section headers, checkbox-only, too generic)."""
    t = text.strip()
    if not t or len(t) < 8:
        return True
    # Pure section headers like "# === SECTION 2 ==="
    if re.match(r'^#+\s*=+', t):
        return True
    # Lines that are just checkboxes or status markers
    if re.match(r'^[\[\]✓✗✅⚠️ ]+$', t):
        return True
    # Lines like "Verify in-game" or "N/A"
    if t.lower() in ("verify in-game", "n/a", "none", "none known"):
        return True
    # Very generic lines
    if t.lower().startswith("bloodmoon, tribunal"):
        return True
    return False

def _truncate(text, maxlen=150):
    """Truncate a string, adding ... if needed."""
    if len(text) <= maxlen:
        return text
    return text[:maxlen-3].rstrip() + "..."

def extract_key_info(plugin_name, analysis_results, mlox_data, nexus_map):
    """Synthesize extracted info into compact entry fields."""
    entry = {
        "requirements": [],
        "conflicts": [],
        "patches": [],
        "order_advice": [],
        "notes": [],
        "nexus_id": None,
        "description": None,
    }
    
    pl = plugin_name.lower()
    base = os.path.splitext(plugin_name)[0]
    base_spaced = base.replace("_", " ").lower()
    
    # Nexus ID lookup
    for key, nid in nexus_map.items():
        if nid == "??" or nid == "0":
            continue
        if base_spaced in key or key in base_spaced:
            entry["nexus_id"] = nid
            break
    
    # mlox data
    if pl in mlox_data:
        md = mlox_data[pl]
        for o in md["orders"]:
            entry["order_advice"].append(o)
        for c in md["conflicts"]:
            entry["conflicts"].append(_strip_label(c))
        for r in md["requires"]:
            entry["requirements"].append(r)
    
    # Analysis file snippets - extract and clean
    seen_reqs = set()
    seen_conflicts = set()
    seen_patches = set()
    seen_orders = set()
    
    for ar in analysis_results:
        for raw_snippet in ar["snippets"]:
            snippet = _strip_label(raw_snippet)
            if _is_noise(snippet):
                continue
            
            s_lower = snippet.lower()
            snippet_clean = _truncate(snippet)
            
            # Categorize by keyword (priority order)
            categorized = False
            
            # Conflicts
            if any(kw in s_lower for kw in ["conflict", "incompatible", "mutually exclusive"]):
                key = snippet_clean[:60].lower()
                if key not in seen_conflicts and len(entry["conflicts"]) < 3:
                    seen_conflicts.add(key)
                    entry["conflicts"].append(snippet_clean)
                    categorized = True
            
            # Requirements
            if not categorized and any(kw in s_lower for kw in ["require", "depends on", "dependency", "needs .es"]):
                key = snippet_clean[:60].lower()
                if key not in seen_reqs and len(entry["requirements"]) < 3:
                    seen_reqs.add(key)
                    entry["requirements"].append(snippet_clean)
                    categorized = True
            
            # Patches
            if not categorized and any(kw in s_lower for kw in ["patch", "compatibility fix"]):
                key = snippet_clean[:60].lower()
                if key not in seen_patches and len(entry["patches"]) < 2:
                    seen_patches.add(key)
                    entry["patches"].append(snippet_clean)
                    categorized = True
            
            # Order advice
            if not categorized and any(kw in s_lower for kw in ["load before", "load after", "load order", "must load"]):
                key = snippet_clean[:60].lower()
                if key not in seen_orders and len(entry["order_advice"]) < 2:
                    seen_orders.add(key)
                    entry["order_advice"].append(snippet_clean)
                    categorized = True
    
    return entry

def format_entry(plugin_name, info):
    """Format a compact doc entry matching load_order_tweaked_compact.txt style."""
    lines = [plugin_name]
    
    # Requirements - clean and concise
    reqs = [r for r in info.get("requirements", []) if r and not _is_noise(r)]
    if reqs:
        lines.append(f"- Requirements: {'; '.join(reqs[:3])}")
    else:
        lines.append("- Requirements: Bloodmoon, Tribunal")
    
    # Conflicts
    conflicts = [c for c in info.get("conflicts", []) if c and not _is_noise(c)]
    if conflicts:
        lines.append(f"- Conflicts: {'; '.join(conflicts[:3])}")
    else:
        lines.append("- Conflicts: NONE known")
    
    # Patches  
    patches = [p for p in info.get("patches", []) if p and not _is_noise(p)]
    if patches:
        lines.append(f"- Suggested PATCH: {'; '.join(patches[:2])}")
    else:
        lines.append("- Suggested PATCH: NONE")
    
    # Order advice
    orders = [o for o in info.get("order_advice", []) if o and not _is_noise(o)]
    if orders:
        lines.append(f"- ORDER advice: {'; '.join(orders[:2])}")
    else:
        lines.append("- ORDER advice: N/A")
    
    # Test checklist
    lines.append("- Test checklist: Verify in-game")
    
    # Nexus ID
    if info.get("nexus_id") and info["nexus_id"] != "??":
        lines.append(f"- Nexus: {info['nexus_id']}")
    
    return "\n".join(lines)

def main():
    print("Loading undocumented plugins...")
    plugins = load_undocumented()
    print(f"Found {len(plugins)} undocumented plugins")
    
    print("Loading analysis files...")
    analysis_files = scan_analysis_files()
    print(f"Loaded {len(analysis_files)} analysis files")
    
    print("Building Nexus ID map...")
    nexus_map = build_nexus_map()
    print(f"Found {len(nexus_map)} Nexus entries")
    
    print("Building mlox rules index...")
    mlox_data = build_mlox_data()
    print(f"Indexed {len(mlox_data)} plugin rules")
    
    output_lines = []
    output_lines.append("")
    output_lines.append("=" * 72)
    output_lines.append("=== AUTO-GENERATED PLUGIN ENTRIES (Feb 2026 alignment pass) ===")
    output_lines.append("=== Source: analysis docs, mlox rules, nexus_id_database ===")
    output_lines.append("=" * 72)
    output_lines.append("")
    
    documented_count = 0
    enriched_count = 0
    
    for plugin in plugins:
        # Search analysis files
        analysis_results = find_plugin_in_analyses(plugin, analysis_files)
        
        # Extract and synthesize
        info = extract_key_info(plugin, analysis_results, mlox_data, nexus_map)
        
        # Count enrichment
        has_data = bool(info["conflicts"] or info["order_advice"] or info["requirements"] 
                       or info["patches"] or info["nexus_id"] or info["description"])
        if has_data:
            enriched_count += 1
        
        entry = format_entry(plugin, info)
        output_lines.append(entry)
        documented_count += 1
    
    output_path = os.path.join(BS_FILES, "_compact_entries_generated.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines))
    
    print(f"\nGenerated {documented_count} entries ({enriched_count} with data from analysis)")
    print(f"Output: {output_path}")

if __name__ == "__main__":
    main()
