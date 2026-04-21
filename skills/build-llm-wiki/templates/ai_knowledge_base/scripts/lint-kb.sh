#!/bin/bash
# KB Lint — Validates the knowledge base for staleness, broken references, and missing entries.
# Stack-agnostic: reads _meta.generated from registry/*.json + checks for expected files.
# Drift detection (file count matches reality) is delegated to per-stack extractors that
# stamp _meta.totals at generate-registry.sh time — this script only flags when reality
# has changed more recently than the registry.
#
# Run: ./ai_knowledge_base/scripts/lint-kb.sh
# When: weekly via /schedule, or before PR merge.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KB_DIR="$(dirname "$SCRIPT_DIR")"
PROJECT_ROOT="$(dirname "$KB_DIR")"

cd "$PROJECT_ROOT"

echo "=== KB Lint Report ==="
echo "Date: $(date +%Y-%m-%d)"
echo "KB:   $KB_DIR"
echo ""

ERRORS=0
WARNINGS=0

# ─── Check 1: Registry files exist and are not empty ──
echo "--- Check 1: Registry file existence ---"
for f in endpoints.json entities.json services.json queries.json config-map.json; do
    if [ ! -s "$KB_DIR/registry/$f" ]; then
        echo "  ERROR: registry/$f is missing or empty"
        ERRORS=$((ERRORS + 1))
    else
        size=$(wc -c < "$KB_DIR/registry/$f" | tr -d ' ')
        echo "  OK: registry/$f ($size bytes)"
    fi
done

# ─── Check 2: Staleness — read _meta.generated ISO date ──
echo ""
echo "--- Check 2: Staleness (>30 days = warning, >90 days = error) ---"
for f in "$KB_DIR"/registry/*.json "$KB_DIR"/graphs/*.json; do
    [ ! -f "$f" ] && continue
    gen=$(python3 -c "
import json, sys
try:
    d = json.load(open('$f'))
    print(d.get('_meta', {}).get('generated', 'unknown'))
except Exception:
    print('unknown')
" 2>/dev/null || echo "unknown")
    if [ "$gen" = "unknown" ] || [[ "$gen" == YYYY* ]]; then
        echo "  WARNING: $(basename $f) has no _meta.generated date (or placeholder)"
        WARNINGS=$((WARNINGS + 1))
        continue
    fi
    days=$(python3 -c "
from datetime import date, datetime
try:
    d = datetime.fromisoformat('$gen'.replace('Z', '+00:00')).date()
    print((date.today() - d).days)
except Exception:
    print(-1)
" 2>/dev/null || echo "-1")
    if [ "$days" -lt 0 ]; then
        echo "  WARNING: $(basename $f) has unparseable _meta.generated ($gen)"
        WARNINGS=$((WARNINGS + 1))
    elif [ "$days" -gt 90 ]; then
        echo "  ERROR: $(basename $f) is ${days} days old (generated: $gen)"
        ERRORS=$((ERRORS + 1))
    elif [ "$days" -gt 30 ]; then
        echo "  WARNING: $(basename $f) is ${days} days old (generated: $gen)"
        WARNINGS=$((WARNINGS + 1))
    else
        echo "  OK: $(basename $f) is ${days} days old"
    fi
done

# ─── Check 3: Registry vs reality — delegates to stack-pack if present ──
echo ""
echo "--- Check 3: Registry-vs-reality drift (stack-pack dispatch) ---"
STACK_DRIFT_HOOK=""
for hook in "$PROJECT_ROOT/.repo-mind-stack-pack/drift-check.sh" \
            "$PROJECT_ROOT/.kb-stack-pack/drift-check.sh"; do
    [ -x "$hook" ] && { STACK_DRIFT_HOOK="$hook"; break; }
done
if [ -n "$STACK_DRIFT_HOOK" ]; then
    if "$STACK_DRIFT_HOOK" "$KB_DIR"; then
        echo "  OK: drift check passed"
    else
        echo "  WARNING: stack-pack drift check flagged changes — run generate-registry.sh"
        WARNINGS=$((WARNINGS + 1))
    fi
else
    echo "  (skipped — no stack-pack drift-check.sh available)"
fi

# ─── Check 4: Annotation files exist (business-rules / gotchas / decisions) ──
echo ""
echo "--- Check 4: Annotation files ---"
for f in business-rules.md gotchas.md decisions.md; do
    if [ ! -s "$KB_DIR/annotations/$f" ]; then
        echo "  WARNING: annotations/$f is missing or empty"
        WARNINGS=$((WARNINGS + 1))
    else
        echo "  OK: annotations/$f exists"
    fi
done

# ─── Check 5: index.json references resolve ──
echo ""
echo "--- Check 5: index.json references ---"
if [ -f "$KB_DIR/index.json" ]; then
    python3 <<PYEOF
import json, os, sys
warnings = 0
errors = 0
idx = json.load(open("$KB_DIR/index.json"))
for category in ("registry", "graphs"):
    for key, rel in (idx.get(category) or {}).items():
        if not rel or rel.startswith("<"):
            continue
        path = os.path.join("$KB_DIR", rel)
        if not os.path.isfile(path):
            print(f"  ERROR: index.json references missing file: {rel}")
            errors += 1
for category in ("traces", "patterns", "annotations"):
    for rel in idx.get(category) or []:
        if not rel or rel.startswith("<"):
            continue
        path = os.path.join("$KB_DIR", rel)
        if not os.path.isfile(path):
            print(f"  WARNING: index.json references missing file: {rel}")
            warnings += 1
sys.exit(100 + errors if errors else 200 + warnings if warnings else 0)
PYEOF
    rc=$?
    if [ "$rc" -ge 100 ] && [ "$rc" -lt 200 ]; then
        ERRORS=$((ERRORS + rc - 100))
    elif [ "$rc" -ge 200 ]; then
        WARNINGS=$((WARNINGS + rc - 200))
    else
        echo "  OK: all index.json references resolve"
    fi
else
    echo "  WARNING: index.json missing"
    WARNINGS=$((WARNINGS + 1))
fi

# ─── Summary ──
echo ""
echo "=== Summary ==="
echo "Errors:   $ERRORS"
echo "Warnings: $WARNINGS"
echo ""

if [ "$ERRORS" -gt 0 ]; then
    echo "FAIL — $ERRORS error(s). Run generate-registry.sh + generate-graphs.sh to refresh."
    exit 1
fi
echo "PASS — KB is healthy (${WARNINGS} warning(s))"
exit 0
