#!/bin/bash
# KB Health Report — coverage + freshness dashboard.
# Stack-agnostic: reads registry/graphs/traces/patterns/annotations metadata and prints
# a human-readable snapshot. Safe to run any time; no mutation.
#
# Run: ./ai_knowledge_base/scripts/kb-health-report.sh
# When: on-demand; good output to paste into a tranche's POSTMORTEM.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KB_DIR="$(dirname "$SCRIPT_DIR")"
PROJECT_ROOT="$(dirname "$KB_DIR")"
cd "$PROJECT_ROOT"

echo "╔════════════════════════════════════════════════════════╗"
echo "║  KB Health Report                                      ║"
echo "║  $(date +"%Y-%m-%d %H:%M %Z")                                  ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

# ─── Registry coverage ──
echo "─── Registry coverage ───"
if [ -d "$KB_DIR/registry" ]; then
    python3 <<PYEOF
import json, os
REG = "$KB_DIR/registry"
for f in sorted(os.listdir(REG)):
    if not f.endswith(".json"):
        continue
    try:
        d = json.load(open(os.path.join(REG, f)))
        totals = (d.get("_meta") or {}).get("totals") or {}
        gen = (d.get("_meta") or {}).get("generated", "?")
        tot_str = ", ".join(f"{k}={v}" for k, v in totals.items()) or "(no totals)"
        print(f"  {f:22s}  {tot_str:40s}  generated: {gen}")
    except Exception as e:
        print(f"  {f:22s}  PARSE ERROR — {e}")
PYEOF
else
    echo "  (no registry/ directory — run generate-registry.sh first)"
fi
echo ""

# ─── Graph coverage ──
echo "─── Graph coverage ───"
if [ -d "$KB_DIR/graphs" ]; then
    python3 <<PYEOF
import json, os
G = "$KB_DIR/graphs"
for f in sorted(os.listdir(G)):
    if not f.endswith(".json"):
        continue
    try:
        d = json.load(open(os.path.join(G, f)))
        n = len(d.get("nodes", []))
        e = len(d.get("edges", []))
        gen = (d.get("_meta") or {}).get("generated", "?")
        print(f"  {f:30s}  {n:4d} nodes, {e:4d} edges   generated: {gen}")
    except Exception as e:
        print(f"  {f:30s}  PARSE ERROR — {e}")
PYEOF
fi
echo ""

# ─── Prose coverage ──
echo "─── Human-curated content ───"
for dir in traces patterns annotations raw; do
    [ -d "$KB_DIR/$dir" ] || continue
    count=$(find "$KB_DIR/$dir" -type f \( -name "*.md" -o -name "*.txt" \) ! -name "README.md" 2>/dev/null | wc -l | tr -d ' ')
    echo "  $dir/:        $count file(s)"
done
echo ""

# ─── Feedback log ──
if [ -f "$KB_DIR/feedback.jsonl" ]; then
    lines=$(grep -cv '^$' "$KB_DIR/feedback.jsonl" 2>/dev/null || echo 0)
    echo "─── Feedback log ───"
    echo "  feedback.jsonl: $lines entrie(s)"
    echo ""
fi

# ─── Papers (sibling of this KB, usually) ──
PAPERS="$PROJECT_ROOT/papers"
if [ -d "$PAPERS" ]; then
    paper_count=$(find "$PAPERS" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l | tr -d ' ')
    echo "─── Papers (sibling) ───"
    echo "  papers/:       $paper_count paper(s)"
    echo ""
fi

# ─── Lint verdict ──
echo "─── Lint verdict ───"
if "$SCRIPT_DIR/lint-kb.sh" >/dev/null 2>&1; then
    echo "  ✓ lint passed"
else
    echo "  ⚠  lint reported warnings/errors — run lint-kb.sh for details"
fi
echo ""

echo "─── Next suggested action ───"
if [ ! -f "$KB_DIR/registry/endpoints.json" ] || [ ! -s "$KB_DIR/registry/endpoints.json" ]; then
    echo "  → Run generate-registry.sh to populate the registry."
elif [ $(find "$KB_DIR/patterns" -name "*.md" ! -name "README.md" 2>/dev/null | wc -l) -eq 0 ]; then
    echo "  → Write patterns/*.md during the next /build-llm-wiki tranche."
elif [ ! -s "$KB_DIR/annotations/gotchas.md" ]; then
    echo "  → Populate annotations/gotchas.md — it's empty."
else
    echo "  → KB is populated; next /build-llm-wiki tranche can focus on new clusters."
fi
