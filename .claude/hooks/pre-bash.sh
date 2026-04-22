#!/bin/bash
# Wrapper: Claude Code PreToolUse(Bash) -> validate-bash.sh
# Translates stdin JSON { tool_input: { command } } into a positional arg.

set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

INPUT_JSON="$(cat)"
CMD="$(printf '%s' "$INPUT_JSON" | python3 -c 'import json,sys; d=json.load(sys.stdin); print((d.get("tool_input") or {}).get("command",""))' 2>/dev/null)"

# No command to evaluate -- allow.
if [ -z "$CMD" ]; then
  echo '{"decision":"allow"}'
  exit 0
fi

exec bash "$SCRIPT_DIR/validate-bash.sh" "$CMD"
