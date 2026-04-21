#!/bin/bash
# signal.sh — Operator-invoked flag for urgent events.
#
# Usage:
#   tools/signal.sh "I'm stuck on the Check 2 step"
#   tools/signal.sh --block "Waiting on human answer for CSW-013"
#   tools/signal.sh --done "Tranche 1 complete, ready for review"
#
# What it does:
#   1. Appends a flagged entry to JOURNAL.md
#   2. Commits the JOURNAL.md change with a structured subject line
#   3. Pushes to origin (so a remote observer sees it immediately)
#
# This is the "shout to alpha" channel. Use sparingly for real signals.

set -e

ROOT="$(git rev-parse --show-toplevel 2>/dev/null)"
if [ -z "$ROOT" ]; then
    echo "✗ signal.sh must be run inside a git repo" >&2
    exit 1
fi

FLAG=""
case "$1" in
    --block)    FLAG="🚧 BLOCK"; shift ;;
    --done)     FLAG="✅ DONE"; shift ;;
    --help|-h|"")
        echo "Usage: tools/signal.sh [--block|--done] \"message\""
        echo "  default flag: 🔔 SIGNAL"
        echo "  --block: marks a blocker waiting for external input"
        echo "  --done:  marks a milestone complete"
        exit 0
        ;;
    *)          FLAG="🔔 SIGNAL" ;;
esac

MESSAGE="$*"
if [ -z "$MESSAGE" ]; then
    echo "✗ signal.sh: provide a message" >&2
    exit 1
fi

TS="$(date -u +'%Y-%m-%dT%H:%M:%SZ')"

# Ensure JOURNAL.md exists
if [ ! -f "$ROOT/JOURNAL.md" ]; then
    echo "# JOURNAL" > "$ROOT/JOURNAL.md"
    echo "" >> "$ROOT/JOURNAL.md"
fi

# Append the flagged entry
echo "" >> "$ROOT/JOURNAL.md"
echo "### $FLAG — \`$TS\`" >> "$ROOT/JOURNAL.md"
echo "" >> "$ROOT/JOURNAL.md"
echo "$MESSAGE" >> "$ROOT/JOURNAL.md"
echo "" >> "$ROOT/JOURNAL.md"

# Commit + push
git add "$ROOT/JOURNAL.md"
git commit -m "signal: $FLAG — $MESSAGE" --no-verify 2>&1 | tail -2
echo "✓ signal.sh: flagged and committed. Post-commit hook will push to origin."
