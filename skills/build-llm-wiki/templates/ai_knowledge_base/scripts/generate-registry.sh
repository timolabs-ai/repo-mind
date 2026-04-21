#!/bin/bash
# KB Registry Generator — emits 5 registry/*.json files.
# Stack-agnostic dispatcher: delegates real extraction to a per-stack hook
# `$PROJECT_ROOT/.repo-mind-stack-pack/extract-registry.sh` (provided by the
# stack-pack for whichever language this codebase uses — Spring/FastAPI/Flask/
# Express/…).
#
# Run: ./ai_knowledge_base/scripts/generate-registry.sh
# When: on every build, merge to main, or on-demand via /kb-update skill.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KB_DIR="$(dirname "$SCRIPT_DIR")"
PROJECT_ROOT="$(dirname "$KB_DIR")"
REGISTRY_DIR="$KB_DIR/registry"
GIT_SHA=$(git -C "$PROJECT_ROOT" rev-parse --short HEAD 2>/dev/null || echo "unknown")
NOW=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

mkdir -p "$REGISTRY_DIR"
cd "$PROJECT_ROOT"

echo "=== Generating registry/ ==="
echo "Project:   $PROJECT_ROOT"
echo "Pinned:    $GIT_SHA"
echo "Timestamp: $NOW"
echo ""

# ─── Locate the stack-pack's extract-registry hook ──
STACK_HOOK=""
for hook in "$PROJECT_ROOT/.repo-mind-stack-pack/extract-registry.sh" \
            "$PROJECT_ROOT/.kb-stack-pack/extract-registry.sh"; do
    [ -x "$hook" ] && { STACK_HOOK="$hook"; break; }
done

if [ -z "$STACK_HOOK" ]; then
    echo "⚠  No stack-pack extract-registry.sh found."
    echo "   Expected at one of:"
    echo "     - \$PROJECT_ROOT/.repo-mind-stack-pack/extract-registry.sh"
    echo "     - \$PROJECT_ROOT/.kb-stack-pack/extract-registry.sh"
    echo ""
    echo "   Options:"
    echo "   1. Install a stack-pack from ~/.claude/skills/onboard-codebase/stack-packs/"
    echo "   2. Hand-populate registry/*.json by following ../SCHEMA.md"
    echo "   3. Re-run /onboard-codebase — it wires the pack when the stack is detected."
    echo ""
    echo "This run will produce empty-scaffold registry files (preserves shape)."
    GENERATE_EMPTY=1
else
    echo "→ Dispatching to: $STACK_HOOK"
    GENERATE_EMPTY=0
fi

# ─── Write scaffolded files (or let the hook populate them) ──
if [ "$GENERATE_EMPTY" = "1" ]; then
    for file_stem in endpoints entities services queries config-map; do
        case "$file_stem" in
            endpoints)   key="modules" ;;
            entities)    key="entities" ;;
            services)    key="services" ;;
            queries)     key="modules" ;;
            config-map)  key="properties" ;;
        esac
        cat > "$REGISTRY_DIR/${file_stem}.json" <<EOF
{
  "_meta": {
    "generated": "$NOW",
    "source": "scaffold (no stack-pack) against SHA $GIT_SHA",
    "totals": {"$key": 0},
    "note": "Empty scaffold. Install a stack-pack or populate by hand per ../SCHEMA.md."
  },
  "$key": []
}
EOF
        echo "  ✓ scaffolded registry/${file_stem}.json"
    done
else
    # Hook is responsible for writing all 5 files.
    # Environment it gets:
    #   KB_DIR            — the ai_knowledge_base/ root
    #   REGISTRY_DIR      — where JSON files must land
    #   PROJECT_ROOT      — the codebase root
    #   GIT_SHA, NOW      — already resolved
    # Hook contract: must emit 5 JSON files (endpoints, entities, services, queries, config-map)
    # and set _meta.generated = $NOW, _meta.source with the SHA.
    KB_DIR="$KB_DIR" REGISTRY_DIR="$REGISTRY_DIR" PROJECT_ROOT="$PROJECT_ROOT" \
        GIT_SHA="$GIT_SHA" NOW="$NOW" \
        "$STACK_HOOK"
fi

# ─── Sanity: re-read and report counts ──
echo ""
echo "--- Registry summary ---"
python3 <<PYEOF
import json, os
REGISTRY_DIR = os.environ.get("REGISTRY_DIR", "$REGISTRY_DIR")
for f in sorted(os.listdir(REGISTRY_DIR)):
    if not f.endswith(".json"):
        continue
    path = os.path.join(REGISTRY_DIR, f)
    try:
        d = json.load(open(path))
        totals = (d.get("_meta") or {}).get("totals", {})
        summary = ", ".join(f"{k}={v}" for k, v in totals.items()) or "no totals"
        print(f"  {f}: {summary}")
    except Exception as e:
        print(f"  {f}: PARSE ERROR — {e}")
PYEOF

echo ""
echo "=== Done ==="
