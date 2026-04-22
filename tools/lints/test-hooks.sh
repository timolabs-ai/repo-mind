#!/usr/bin/env bash
# test-hooks.sh
# =============
#
# End-to-end smoke test for the repo-mind git hooks.
#
# Exercises the pre-commit and commit-msg hooks on a throwaway scratch
# branch so real history is never touched. Creates intentionally-bad
# content, attempts commits, and asserts the hooks reject (or accept)
# as expected.
#
# Safe to run from a freshly-cloned repo: no network, no pushes, no
# edits to tracked files. Stashes any uncommitted changes at start and
# pops them at the end.
#
# Usage:
#   bash tools/lints/test-hooks.sh
#
# Exit status: 0 if all tests pass, 1 otherwise.

set -uo pipefail

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)"
if [[ -z "${REPO_ROOT}" ]]; then
  echo "test-hooks: not inside a git work tree" >&2
  exit 1
fi
cd "${REPO_ROOT}"

# Ensure the repo's hooks are actually wired. If the user hasn't run
# `git config core.hooksPath .githooks`, this test would silently pass
# because no hook would fire at all.
CONFIGURED_HOOKS_PATH="$(git config --get core.hooksPath 2>/dev/null || true)"
if [[ "${CONFIGURED_HOOKS_PATH}" != ".githooks" ]]; then
  echo "test-hooks: core.hooksPath is '${CONFIGURED_HOOKS_PATH:-unset}', expected '.githooks'" >&2
  echo "test-hooks: run 'git config core.hooksPath .githooks' first" >&2
  exit 1
fi

TS="$(date +%s)"
SCRATCH_BRANCH="test-hooks-${TS}"
START_BRANCH="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo main)"
TEST_DIR="tools/lints/__test_hooks_tmp__"
STASHED=0

# Stash any pre-existing TRACKED dirty state so we start from a clean
# tracked working tree. Intentionally do NOT pass `-u`: untracked files
# may include files the hooks themselves depend on (e.g. `.githooks/` or
# `tools/lints/` in a partially-committed repo), and `git stash -u` would
# yank those away, silently disabling the hooks we're trying to test.
if [[ -n "$(git diff --name-only)$(git diff --cached --name-only)" ]]; then
  if git stash push -m "test-hooks-${TS} autostash" >/dev/null 2>&1; then
    STASHED=1
  fi
fi

# Create scratch branch so every commit we make (or try to make) is
# isolated and trivially throwaway.
git checkout -b "${SCRATCH_BRANCH}" >/dev/null 2>&1

cleanup() {
  # Reset any staged-but-uncommitted state from a failed/in-progress test.
  git reset --hard HEAD >/dev/null 2>&1 || true
  # Remove scratch files that might still be on disk but untracked.
  rm -rf "${TEST_DIR}"
  # Drop any test commits by bailing back to the starting branch.
  git checkout "${START_BRANCH}" >/dev/null 2>&1 || true
  git branch -D "${SCRATCH_BRANCH}" >/dev/null 2>&1 || true
  if [[ "${STASHED}" -eq 1 ]]; then
    if ! git stash pop >/dev/null 2>&1; then
      echo "test-hooks: WARNING — 'git stash pop' failed; your pre-test changes are preserved in the stash list. Recover with 'git stash list' + 'git stash apply <ref>'." >&2
    fi
  fi
}
trap cleanup EXIT

mkdir -p "${TEST_DIR}"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

PASSED=0
FAILED=0
FAILED_TESTS=()

pass() {
  PASSED=$((PASSED + 1))
  echo "  PASS: $1"
}

fail() {
  FAILED=$((FAILED + 1))
  FAILED_TESTS+=("$1")
  echo "  FAIL: $1"
  if [[ -n "${2:-}" ]]; then
    printf '    %s\n' "$2"
  fi
}

# Reset working tree + index between tests so each one starts clean.
reset_tree() {
  git reset --hard HEAD >/dev/null 2>&1 || true
  rm -rf "${TEST_DIR}"
  mkdir -p "${TEST_DIR}"
}

# Seed an initial commit on the scratch branch so `git reset --hard HEAD`
# between tests has something to reset to. Use a clean file + message so
# the hooks don't trip on our own scaffolding.
SEED_FILE="${TEST_DIR}/seed.md"
echo "seed" > "${SEED_FILE}"
git add "${SEED_FILE}" >/dev/null 2>&1
# First commit uses the skip hatch so we don't depend on every lint
# passing just to bootstrap the test harness.
REPO_MIND_SKIP_LINTS="bootstrap scratch branch for hook smoke test" \
  git commit -m "test-hooks: seed scratch branch" >/dev/null 2>&1 || {
    echo "test-hooks: could not seed scratch branch" >&2
    exit 1
  }

# ---------------------------------------------------------------------------
# Test 1: emoji in staged markdown → pre-commit blocks with E001
# ---------------------------------------------------------------------------

reset_tree
BAD_FILE="${TEST_DIR}/bad.md"
# A rocket emoji (U+1F680) in prose — should trip lint_no_emoji.
printf 'This is a bad doc with an emoji: \xF0\x9F\x9A\x80\n' > "${BAD_FILE}"
git add "${BAD_FILE}" >/dev/null 2>&1

OUTPUT="$(git commit -m "feat: test emoji rejection" 2>&1)"
RC=$?
if [[ "${RC}" -ne 0 ]] && echo "${OUTPUT}" | grep -q "E001"; then
  pass "emoji in staged markdown blocked by pre-commit (E001)"
else
  fail "emoji test" "rc=${RC}, output=${OUTPUT}"
fi

# ---------------------------------------------------------------------------
# Test 2: Claude co-author footer → commit-msg blocks with E005
# ---------------------------------------------------------------------------

reset_tree
CLEAN_FILE="${TEST_DIR}/clean.md"
echo "a clean line of prose" > "${CLEAN_FILE}"
git add "${CLEAN_FILE}" >/dev/null 2>&1

OUTPUT="$(git commit \
  --message="feat: thing" \
  --message="Co-Authored-By: Claude <noreply@anthropic.com>" 2>&1)"
RC=$?
if [[ "${RC}" -ne 0 ]] && echo "${OUTPUT}" | grep -q "E005"; then
  pass "Claude co-author footer blocked by commit-msg (E005)"
else
  fail "claude coauthor test" "rc=${RC}, output=${OUTPUT}"
fi

# ---------------------------------------------------------------------------
# Test 3: skip hatch without reason → hooks reject
# ---------------------------------------------------------------------------

reset_tree
printf 'again with emoji \xF0\x9F\x9A\x80\n' > "${BAD_FILE}"
git add "${BAD_FILE}" >/dev/null 2>&1

OUTPUT="$(REPO_MIND_SKIP_LINTS=1 git commit -m "feat: bogus skip" 2>&1)"
RC=$?
if [[ "${RC}" -ne 0 ]]; then
  pass "skip hatch without valid reason rejected"
else
  fail "skip-hatch-no-reason test" "rc=${RC}, output=${OUTPUT}"
fi

# ---------------------------------------------------------------------------
# Test 4: skip hatch with a valid reason → passes, writes audit log
# ---------------------------------------------------------------------------

reset_tree
SKIP_FILE="${TEST_DIR}/skippable.md"
printf 'skippable file with emoji \xF0\x9F\x9A\x80\n' > "${SKIP_FILE}"
git add "${SKIP_FILE}" >/dev/null 2>&1

LOG_PATH=".git/skipped-lints.log"
LINES_BEFORE=0
if [[ -f "${LOG_PATH}" ]]; then
  LINES_BEFORE=$(wc -l < "${LOG_PATH}" | tr -d ' ')
fi

OUTPUT="$(REPO_MIND_SKIP_LINTS="valid bypass reason for smoke test" \
  git commit -m "feat: intentional bypass" 2>&1)"
RC=$?

LINES_AFTER=0
if [[ -f "${LOG_PATH}" ]]; then
  LINES_AFTER=$(wc -l < "${LOG_PATH}" | tr -d ' ')
fi

if [[ "${RC}" -eq 0 ]] && [[ "${LINES_AFTER}" -gt "${LINES_BEFORE}" ]]; then
  pass "skip hatch with valid reason accepted + audit-logged"
else
  fail "skip-hatch-valid-reason test" "rc=${RC}, lines_before=${LINES_BEFORE}, lines_after=${LINES_AFTER}, output=${OUTPUT}"
fi

# ---------------------------------------------------------------------------
# Test 5: clean file + clean message → commit succeeds
# ---------------------------------------------------------------------------

reset_tree
GOOD_FILE="${TEST_DIR}/good.md"
echo "a perfectly ordinary sentence." > "${GOOD_FILE}"
git add "${GOOD_FILE}" >/dev/null 2>&1

OUTPUT="$(git commit -m "feat: happy path" 2>&1)"
RC=$?
if [[ "${RC}" -eq 0 ]]; then
  pass "clean file + clean message committed successfully"
else
  fail "happy-path test" "rc=${RC}, output=${OUTPUT}"
fi

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

echo ""
if [[ "${FAILED}" -eq 0 ]]; then
  echo "test-hooks: ${PASSED} passed, 0 failed"
  exit 0
fi

echo "test-hooks: ${PASSED} passed, ${FAILED} failed"
for t in "${FAILED_TESTS[@]}"; do
  echo "  - ${t}"
done
exit 1
