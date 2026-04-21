#!/bin/bash
# install.sh — Install the repo-mind Skills into Claude Code
#
# What this does:
#   Copies the 3 Skills (build-llm-wiki, onboard-codebase, cockpit) from this
#   repo into ~/.claude/skills/ so Claude Code can find them. Backs up any
#   existing copies with a timestamp suffix.
#
# What this does NOT do:
#   - Install Claude Code itself (install it separately: https://claude.ai/claude-code)
#   - Install python3, npx, gh, or any other runtime — just verifies they exist
#   - Configure any credentials or per-engagement state
#
# Usage:
#   ./install.sh            # install with confirmations
#   ./install.sh --yes      # install without prompts (CI-friendly)

set -e

REPO_ROOT="$(cd "$(dirname "$0")" && pwd)"
SKILLS_SRC="$REPO_ROOT/skills"
SKILLS_DST="$HOME/.claude/skills"
TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
YES_FLAG="${1:-}"

echo "═══════════════════════════════════════════════════════════════"
echo "  repo-mind installer"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "Source:      $SKILLS_SRC"
echo "Destination: $SKILLS_DST"
echo ""

# ─── Preflight: runtime checks ───
echo "─── Preflight ───"
missing=0
for cmd in python3 npx git; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "  ✗ $cmd — not found (required)"
        missing=$((missing + 1))
    else
        echo "  ✓ $cmd — $(command -v "$cmd")"
    fi
done
# gh is optional (only needed if you want to create GitHub repos via CLI)
if command -v gh >/dev/null 2>&1; then
    echo "  ✓ gh    — $(command -v gh) (optional, for creating engagement repos)"
else
    echo "  ~ gh    — not found (optional; only needed for 'gh repo create')"
fi
if [ $missing -gt 0 ]; then
    echo ""
    echo "✗ Install aborted: $missing required tool(s) missing. Install them first."
    exit 1
fi
echo ""

# ─── Confirm ───
if [ "$YES_FLAG" != "--yes" ]; then
    echo "This will copy 3 Skills into $SKILLS_DST:"
    echo "  - build-llm-wiki/"
    echo "  - onboard-codebase/  (including engagement-template/)"
    echo "  - cockpit/"
    echo ""
    echo "Existing copies will be backed up with suffix .backup-$TIMESTAMP"
    echo ""
    read -p "Proceed? [y/N] " response
    if [ "$response" != "y" ] && [ "$response" != "Y" ]; then
        echo "Aborted."
        exit 0
    fi
    echo ""
fi

# ─── Install ───
mkdir -p "$SKILLS_DST"
for skill in build-llm-wiki onboard-codebase cockpit; do
    src="$SKILLS_SRC/$skill"
    dst="$SKILLS_DST/$skill"
    if [ ! -d "$src" ]; then
        echo "✗ $skill — source missing at $src"
        exit 1
    fi
    if [ -d "$dst" ]; then
        backup="$dst.backup-$TIMESTAMP"
        mv "$dst" "$backup"
        echo "  ↻ $skill — backed up existing copy to $(basename "$backup")"
    fi
    cp -R "$src" "$dst"
    # Make any python scripts + shell hooks executable
    find "$dst" -type f \( -name '*.py' -o -name '*.sh' \) -exec chmod +x {} \; 2>/dev/null || true
    find "$dst/engagement-template/.githooks" -type f -exec chmod +x {} \; 2>/dev/null || true
    echo "  ✓ $skill"
done

echo ""
echo "─── Install complete ───"
echo ""
echo "Next steps:"
echo "  1. Open Claude Code in any codebase directory"
echo "  2. Run /onboard-codebase <path-to-codebase> to wire it up"
echo "  3. Then /build-llm-wiki <wiki-path> to start analyzing"
echo "  4. /cockpit anytime to see engagement state + next actions"
echo ""
echo "See GETTING_STARTED.md for a 10-minute walkthrough."
