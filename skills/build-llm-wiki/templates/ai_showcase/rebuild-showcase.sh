#!/bin/bash
# rebuild-showcase.sh — one-command chain for refreshing every derived artifact.
#
# Runs from the wiki root. Chains:
#   1. ai_knowledge_base/scripts/generate-registry.sh
#   2. ai_knowledge_base/scripts/generate-graphs.sh
#   3. scripts/regenerate-kb-map.py   (KB-MAP.canvas)
#   4. Rebuild ai_showcase/kb-data.js from registry + graphs
#   5. Stamp {{SHOWCASE_LAST_BUILT}} token in ai_showcase/*.html, presentation/*.html
#
# Exits non-zero on the first failing step. Idempotent. Safe as a post-commit hook
# or weekly cron. Doesn't commit — the caller decides when to commit.
#
# Usage:
#   ./rebuild-showcase.sh [--skip-kb] [--skip-canvas] [--skip-showcase]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SHOWCASE_DIR="$SCRIPT_DIR"
WIKI_ROOT="$(dirname "$SHOWCASE_DIR")"

SKIP_KB=0
SKIP_CANVAS=0
SKIP_SHOWCASE=0
for arg in "$@"; do
    case "$arg" in
        --skip-kb)       SKIP_KB=1 ;;
        --skip-canvas)   SKIP_CANVAS=1 ;;
        --skip-showcase) SKIP_SHOWCASE=1 ;;
        -h|--help)
            sed -n '1,18p' "$0"; exit 0 ;;
    esac
done

cd "$WIKI_ROOT"
echo "=== rebuild-showcase · wiki = $WIKI_ROOT ==="
echo ""

# ─── 1+2. Regenerate KB registry + graphs ─────────────────────────────────
if [ "$SKIP_KB" = "0" ] && [ -d "$WIKI_ROOT/ai_knowledge_base/scripts" ]; then
    echo "→ Regenerating ai_knowledge_base/registry/ ..."
    if [ -x "$WIKI_ROOT/ai_knowledge_base/scripts/generate-registry.sh" ]; then
        "$WIKI_ROOT/ai_knowledge_base/scripts/generate-registry.sh"
    else
        echo "  (skipped — generate-registry.sh not executable)"
    fi
    echo ""
    echo "→ Regenerating ai_knowledge_base/graphs/ ..."
    if [ -x "$WIKI_ROOT/ai_knowledge_base/scripts/generate-graphs.sh" ]; then
        "$WIKI_ROOT/ai_knowledge_base/scripts/generate-graphs.sh"
    else
        echo "  (skipped — generate-graphs.sh not executable)"
    fi
    echo ""
else
    echo "→ KB regeneration: skipped"
    echo ""
fi

# ─── 3. Regenerate KB-MAP.canvas from papers/ ──────────────────────────────
if [ "$SKIP_CANVAS" = "0" ]; then
    REGEN_SCRIPT=""
    for candidate in "$WIKI_ROOT/scripts/regenerate-kb-map.py" \
                     "$HOME/.claude/skills/build-llm-wiki/templates/scripts/regenerate-kb-map.py"; do
        [ -f "$candidate" ] && { REGEN_SCRIPT="$candidate"; break; }
    done
    if [ -n "$REGEN_SCRIPT" ]; then
        echo "→ Regenerating KB-MAP.canvas ..."
        python3 "$REGEN_SCRIPT" "$WIKI_ROOT"
        echo ""
    else
        echo "→ KB-MAP.canvas: skipped (regenerate-kb-map.py not found)"
        echo ""
    fi
fi

# ─── 4. Build ai_showcase/kb-data.js from registry + graphs ────────────────
if [ "$SKIP_SHOWCASE" = "0" ] && [ -d "$WIKI_ROOT/ai_showcase" ]; then
    echo "→ Building ai_showcase/kb-data.js ..."
    python3 <<PYEOF
import json, os, glob, time
wiki = "$WIKI_ROOT"
kb = {}
# Load every registry + graph JSON into one window.KB_DATA object
for pattern in ("ai_knowledge_base/registry/*.json", "ai_knowledge_base/graphs/*.json"):
    for f in sorted(glob.glob(os.path.join(wiki, pattern))):
        key = os.path.basename(f)[:-5]  # strip .json
        try:
            kb[key] = json.load(open(f))
        except Exception as e:
            kb[key] = {"_error": f"parse error: {e}"}
kb["_built"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
kb["_wiki"] = os.path.basename(wiki)
with open(os.path.join(wiki, "ai_showcase", "kb-data.js"), "w") as o:
    o.write("window.KB_DATA = " + json.dumps(kb, default=str) + ";\n")
print(f"  ✓ {len(kb)-2} dataset(s) bundled into kb-data.js")
PYEOF
    echo ""
else
    echo "→ kb-data.js: skipped"
    echo ""
fi

# ─── 5. Stamp SHOWCASE_LAST_BUILT in all HTML ──────────────────────────────
NOW=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
echo "→ Stamping {{SHOWCASE_LAST_BUILT}} = $NOW in HTML pages ..."
for dir in "$WIKI_ROOT/ai_showcase" "$WIKI_ROOT/presentation"; do
    [ -d "$dir" ] || continue
    for html in "$dir"/*.html; do
        [ -f "$html" ] || continue
        if grep -q "{{SHOWCASE_LAST_BUILT}}" "$html" 2>/dev/null; then
            sed -i.bak "s|{{SHOWCASE_LAST_BUILT}}|$NOW|g" "$html" && rm -f "${html}.bak"
            echo "  ✓ $(basename $dir)/$(basename $html)"
        fi
    done
done
echo ""

echo "=== Done ==="
echo ""
echo "Next:"
echo "  • Open the showcase:      open $WIKI_ROOT/ai_showcase/index.html"
echo "  • Present the deck:       open $WIKI_ROOT/presentation/kb-proof.html"
echo "  • Commit the regen:       git add ai_knowledge_base/ KB-MAP.canvas ai_showcase/kb-data.js"
