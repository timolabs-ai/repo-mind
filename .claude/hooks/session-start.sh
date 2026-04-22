#!/bin/bash
# Session orientation for repo-mind. One line to stderr. Never fails.

set -u

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || true)"
[ -n "$ROOT" ] && cd "$ROOT" 2>/dev/null || true

BRANCH="$(git branch --show-current 2>/dev/null || true)"
[ -z "$BRANCH" ] && BRANCH="detached"

CHANGES="$(git status --porcelain 2>/dev/null | wc -l 2>/dev/null | tr -d ' ' || true)"
[ -z "$CHANGES" ] && CHANGES=0

LAST="$(git log -1 --format='%cr' 2>/dev/null || true)"
[ -z "$LAST" ] && LAST="unknown"

WARN=""
case "$BRANCH" in
  main|development)
    if [ "$CHANGES" -gt 0 ] 2>/dev/null; then
      WARN=" | ON PROTECTED BRANCH -- do not commit directly; switch to a feature branch."
    fi
    ;;
esac

if [ "$CHANGES" -gt 30 ] 2>/dev/null; then
  WARN="${WARN} | many uncommitted -- consider splitting into smaller commits."
fi

echo "repo-mind | branch:${BRANCH} | uncommitted:${CHANGES} | last:${LAST}${WARN}" 1>&2
exit 0
