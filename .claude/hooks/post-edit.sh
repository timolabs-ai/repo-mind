#!/bin/bash
# Post-edit advisory for repo-mind.
# Nudges only. Writes to stderr. Never blocks. Exit 0 always.

FILE="$1"
[ -z "$FILE" ] && exit 0

# Normalize: strip leading repo path so pattern matching works on relative form too.
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd 2>/dev/null)"
REL="$FILE"
case "$FILE" in
  "$REPO_ROOT"/*) REL="${FILE#$REPO_ROOT/}" ;;
esac

BASENAME="$(basename "$REL")"

# skills/*/SKILL.md -- docs-sync nudge.
case "$REL" in
  skills/*/SKILL.md)
    echo "[repo-mind] heads-up: you changed a skill -- docs-sync rule applies. Update log.md in the same commit (or add 'skill-change-noted' PR label)." 1>&2
    ;;
esac

# worked/** (any depth) -- append-only warning.
case "$REL" in
  worked/*)
    echo "[repo-mind] WARNING: worked/ is append-only. Never rewrite a past tranche; add a new engagement instead." 1>&2
    ;;
esac

# Public-surface files by basename.
case "$BASENAME" in
  README.md)
    echo "[repo-mind] heads-up: README is public surface. Re-read .claude/rules/voice-and-prose.md before committing. The first 50 lines especially are version-locked." 1>&2
    ;;
  install.sh)
    echo "[repo-mind] heads-up: install.sh is public surface. Smoke-test on a fresh repo clone before merging." 1>&2
    ;;
  package.json|pyproject.toml|LICENSE)
    echo "[repo-mind] heads-up: you edited a release artifact. Requires 'public-surface' PR label." 1>&2
    ;;
esac

exit 0
