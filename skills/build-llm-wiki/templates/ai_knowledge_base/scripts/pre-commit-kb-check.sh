#!/bin/bash
# Git pre-commit hook for KB validation.
# Install: cp ai_knowledge_base/scripts/pre-commit-kb-check.sh .git/hooks/pre-commit
# Or (recommended): run the engagement's git hook setup — `git config core.hooksPath .githooks`
#                   and symlink this into .githooks/pre-commit-kb.
#
# What it does:
#   - If you changed source files → checks whether the KB registry is stale (drift detection
#     via the stack-pack drift hook).
#   - If you changed KB files → validates JSON and referential integrity.
#
# Does NOT block commits unless validate-kb.sh in strict mode reports errors.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Walk up until we find an ai_knowledge_base/ directory.
DIR="$SCRIPT_DIR"
while [ "$DIR" != "/" ] && [ ! -d "$DIR/ai_knowledge_base" ]; do
    DIR="$(dirname "$DIR")"
done
PROJECT_ROOT="$DIR"
KB_DIR="$PROJECT_ROOT/ai_knowledge_base"

if [ ! -d "$KB_DIR" ]; then
    # Not an engagement with a KB — silently pass.
    exit 0
fi

STAGED_FILES=$(git -C "$PROJECT_ROOT" diff --cached --name-only)

# ─── Case 1: KB files were edited — validate ──
if echo "$STAGED_FILES" | grep -qE '^ai_knowledge_base/'; then
    echo "→ KB files in commit; running validate-kb.sh..."
    if ! "$KB_DIR/scripts/validate-kb.sh" --lenient; then
        echo "✗ KB validation failed. Fix errors before committing."
        exit 1
    fi
fi

# ─── Case 2: Source files were edited — check for drift ──
# Stack-pack supplies a drift-check.sh that knows which file patterns matter for this stack.
DRIFT_HOOK=""
for hook in "$PROJECT_ROOT/.repo-mind-stack-pack/drift-check.sh" \
            "$PROJECT_ROOT/.kb-stack-pack/drift-check.sh"; do
    [ -x "$hook" ] && { DRIFT_HOOK="$hook"; break; }
done

if [ -n "$DRIFT_HOOK" ]; then
    # drift-check returns nonzero if source changes likely invalidate the registry.
    if ! "$DRIFT_HOOK" "$KB_DIR" "$STAGED_FILES"; then
        echo ""
        echo "⚠  Source files changed that may have invalidated the KB registry."
        echo "   Regenerate: ./ai_knowledge_base/scripts/generate-registry.sh"
        echo "   Then: git add ai_knowledge_base/ && git commit --amend --no-edit"
        echo ""
        echo "   (commit is allowed; this is advisory)"
    fi
fi

exit 0
