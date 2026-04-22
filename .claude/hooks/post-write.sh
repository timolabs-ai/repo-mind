#!/bin/bash
# Wrapper: Claude Code PostToolUse(Edit|Write|NotebookEdit) -> post-edit.sh
# Translates stdin JSON { tool_input: { file_path } } into a positional arg.

set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

INPUT_JSON="$(cat)"
FILE="$(printf '%s' "$INPUT_JSON" | python3 -c 'import json,sys; d=json.load(sys.stdin); print((d.get("tool_input") or {}).get("file_path",""))' 2>/dev/null)"

# No file path -- nothing to check.
[ -z "$FILE" ] && exit 0

exec bash "$SCRIPT_DIR/post-edit.sh" "$FILE"
