#!/bin/bash
# KB Graph Generator — emits graphs/*.json dependency + relationship maps.
# Stack-agnostic dispatcher; delegates to per-stack hook
# `$PROJECT_ROOT/.repo-mind-stack-pack/extract-graphs.sh`.
#
# Run: ./ai_knowledge_base/scripts/generate-graphs.sh
# When: alongside generate-registry.sh (graphs are derived from registry + raw AST).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KB_DIR="$(dirname "$SCRIPT_DIR")"
PROJECT_ROOT="$(dirname "$KB_DIR")"
GRAPHS_DIR="$KB_DIR/graphs"
GIT_SHA=$(git -C "$PROJECT_ROOT" rev-parse --short HEAD 2>/dev/null || echo "unknown")
NOW=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

mkdir -p "$GRAPHS_DIR"
cd "$PROJECT_ROOT"

echo "=== Generating graphs/ ==="
echo "Project:   $PROJECT_ROOT"
echo "Pinned:    $GIT_SHA"
echo "Timestamp: $NOW"
echo ""

# ─── Locate the stack-pack's extract-graphs hook ──
STACK_HOOK=""
for hook in "$PROJECT_ROOT/.repo-mind-stack-pack/extract-graphs.sh" \
            "$PROJECT_ROOT/.kb-stack-pack/extract-graphs.sh"; do
    [ -x "$hook" ] && { STACK_HOOK="$hook"; break; }
done

if [ -z "$STACK_HOOK" ]; then
    echo "⚠  No stack-pack extract-graphs.sh found."
    echo "   Falling back to empty-scaffold graph files."
    for name in module-dependencies service-call-graph entity-relationships; do
        cat > "$GRAPHS_DIR/${name}.json" <<EOF
{
  "_meta": {
    "generated": "$NOW",
    "source": "scaffold (no stack-pack) against SHA $GIT_SHA",
    "totals": {"nodes": 0, "edges": 0},
    "note": "Empty scaffold. Install a stack-pack or populate by hand per ../SCHEMA.md."
  },
  "nodes": [],
  "edges": []
}
EOF
        echo "  ✓ scaffolded graphs/${name}.json"
    done
else
    echo "→ Dispatching to: $STACK_HOOK"
    KB_DIR="$KB_DIR" GRAPHS_DIR="$GRAPHS_DIR" PROJECT_ROOT="$PROJECT_ROOT" \
        GIT_SHA="$GIT_SHA" NOW="$NOW" \
        "$STACK_HOOK"
fi

# ─── Summary ──
echo ""
echo "--- Graph summary ---"
python3 <<PYEOF
import json, os
GRAPHS_DIR = os.environ.get("GRAPHS_DIR", "$GRAPHS_DIR")
for f in sorted(os.listdir(GRAPHS_DIR)):
    if not f.endswith(".json"):
        continue
    path = os.path.join(GRAPHS_DIR, f)
    try:
        d = json.load(open(path))
        n = len(d.get("nodes", []))
        e = len(d.get("edges", []))
        print(f"  {f}: {n} nodes, {e} edges")
    except Exception as e:
        print(f"  {f}: PARSE ERROR — {e}")
PYEOF

echo ""
echo "=== Done ==="
