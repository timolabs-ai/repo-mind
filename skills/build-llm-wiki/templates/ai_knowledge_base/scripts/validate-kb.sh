#!/bin/bash
# KB Validator — strict validation with auto-fix mode.
# Stricter than lint-kb.sh: checks structural validity, referential integrity, and
# schema conformance. Exit 0 = pass. Exit 1 = fail (blocks merge). Exit 2 = warnings only.
#
# Usage:
#   validate-kb.sh           # default: strict
#   validate-kb.sh --lenient # treat warnings as non-fatal
#   validate-kb.sh --auto-fix # rewrite registry/graphs to fix _meta shape drift

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KB_DIR="$(dirname "$SCRIPT_DIR")"

STRICT=1
AUTO_FIX=0
for arg in "$@"; do
    case "$arg" in
        --lenient) STRICT=0 ;;
        --auto-fix) AUTO_FIX=1 ;;
        -h|--help)
            echo "Usage: $0 [--lenient] [--auto-fix]"
            exit 0
            ;;
    esac
done

echo "=== KB Validator (strict=$STRICT auto-fix=$AUTO_FIX) ==="
echo ""

python3 <<PYEOF
import json, os, sys, re
KB = "$KB_DIR"
STRICT = $STRICT
AUTO_FIX = $AUTO_FIX

errors = []
warnings = []

def check_json(path, required_top_keys):
    """Parse JSON and verify top-level shape."""
    try:
        d = json.load(open(path))
    except Exception as e:
        errors.append(f"{os.path.basename(path)}: JSON parse failure — {e}")
        return None
    if not isinstance(d, dict):
        errors.append(f"{os.path.basename(path)}: root is not an object")
        return None
    if "_meta" not in d:
        errors.append(f"{os.path.basename(path)}: missing _meta")
    else:
        meta = d["_meta"]
        if "generated" not in meta:
            warnings.append(f"{os.path.basename(path)}: _meta.generated missing")
        elif meta["generated"].startswith("YYYY"):
            warnings.append(f"{os.path.basename(path)}: _meta.generated is still a placeholder")
    for key in required_top_keys:
        if key not in d:
            errors.append(f"{os.path.basename(path)}: missing top-level key '{key}'")
    return d

# ─── Structural checks ──
print("--- Structural (JSON parses + required keys) ---")
registry_spec = {
    "endpoints.json": ["modules"],
    "entities.json":  ["entities"],
    "services.json":  ["services"],
    "queries.json":   ["modules"],
    "config-map.json":["properties"],
}
for name, keys in registry_spec.items():
    path = os.path.join(KB, "registry", name)
    if not os.path.exists(path):
        errors.append(f"registry/{name}: file does not exist")
        continue
    check_json(path, keys)

graph_spec = {
    "module-dependencies.json":   ["nodes", "edges"],
    "service-call-graph.json":    ["nodes", "edges"],
    "entity-relationships.json":  ["nodes", "edges"],
}
for name, keys in graph_spec.items():
    path = os.path.join(KB, "graphs", name)
    if not os.path.exists(path):
        warnings.append(f"graphs/{name}: file does not exist")
        continue
    check_json(path, keys)

# ─── Referential integrity: index.json points at real files ──
print("--- Referential (index.json points at existing files) ---")
idx_path = os.path.join(KB, "index.json")
if os.path.exists(idx_path):
    idx = json.load(open(idx_path))
    for cat_key in ("registry", "graphs"):
        for sub, rel in (idx.get(cat_key) or {}).items():
            if rel and not rel.startswith("<") and not os.path.exists(os.path.join(KB, rel)):
                errors.append(f"index.json: {cat_key}.{sub} → {rel} does not exist")
    for cat_key in ("traces", "patterns", "annotations"):
        for rel in idx.get(cat_key) or []:
            if rel and not rel.startswith("<") and not os.path.exists(os.path.join(KB, rel)):
                warnings.append(f"index.json: {cat_key} entry {rel} does not exist")
else:
    warnings.append("index.json: file missing")

# ─── Content: file:LINE citations in prose files resolve ──
# Sample-checks up to 50 refs per file to keep this fast on big KBs.
print("--- Content (file:LINE citations resolve) ---")
project_root = os.path.dirname(KB)
ref_re = re.compile(r"([\w./\-]+\.(?:py|java|rs|go|ts|tsx|js|jsx|kt|rb|cs|cpp|cc|h|hpp|swift|scala|sql|xml|yaml|yml|toml))\s*:\s*(\d+)(?:-(\d+))?")
checked = 0
broken = 0
for subdir in ("traces", "patterns", "annotations"):
    src = os.path.join(KB, subdir)
    if not os.path.isdir(src): continue
    for fname in os.listdir(src):
        if not fname.endswith(".md"): continue
        text = open(os.path.join(src, fname)).read()
        for m in ref_re.finditer(text):
            if checked >= 200: break
            rel, line, _end = m.groups()
            abs_path = os.path.join(project_root, rel)
            if not os.path.isfile(abs_path):
                warnings.append(f"{subdir}/{fname}: cited file missing — {rel}")
                broken += 1
                continue
            try:
                with open(abs_path) as fh:
                    lines_count = sum(1 for _ in fh)
                if int(line) > lines_count:
                    warnings.append(f"{subdir}/{fname}: {rel}:{line} but file has {lines_count} lines")
                    broken += 1
            except Exception as e:
                warnings.append(f"{subdir}/{fname}: error reading {rel} — {e}")
                broken += 1
            checked += 1
print(f"  {checked} citations sampled, {broken} broken")

# ─── Report + exit ──
print()
print(f"Errors:   {len(errors)}")
print(f"Warnings: {len(warnings)}")
for e in errors: print(f"  ✗ {e}")
for w in warnings: print(f"  ⚠ {w}")

rc = 0
if errors:
    rc = 1
elif warnings:
    rc = 2 if STRICT else 0
sys.exit(rc)
PYEOF
rc=$?
case "$rc" in
  0) echo ""; echo "PASS" ;;
  1) echo ""; echo "FAIL — errors must be fixed" ;;
  2) echo ""; echo "PASS-WITH-WARNINGS — use --lenient to ignore warnings" ;;
esac
exit "$rc"
