#!/bin/bash
# Pre-tool validation for repo-mind.
# Blocks dangerous commands with {"decision":"deny","reason":"..."}; otherwise allows.
# Exit 0 always.

INPUT="$1"

# Credential exposure
if echo "$INPUT" | grep -qiE '(printenv|echo[^|]*(PASSWORD|SECRET|API_KEY|TOKEN)|cat[^|]*\.env|cat[^|]*\.key|cat[^|]*\.pem)'; then
  echo '{"decision": "deny", "reason": "Blocked: potential credential exposure (env/secret/key/pem)."}'
  exit 0
fi

# Force operations and filesystem wipes
if echo "$INPUT" | grep -qiE '(git[[:space:]]+push[[:space:]]+--force|git[[:space:]]+push[[:space:]]+-f([[:space:]]|$)|git[[:space:]]+reset[[:space:]]+--hard|rm[[:space:]]+-rf[[:space:]]+/|rm[[:space:]]+-rf[[:space:]]+~)'; then
  echo '{"decision": "deny", "reason": "Blocked: destructive git/filesystem operation."}'
  exit 0
fi

# Publishing -- defense-in-depth; also denied in settings.json.
if echo "$INPUT" | grep -qiE '(npm[[:space:]]+publish|pip[[:space:]]+upload|twine[[:space:]]+upload)'; then
  echo '{"decision": "deny", "reason": "Blocked: publishing is CI-only. Humans/Claude do not publish from local."}'
  exit 0
fi

# Skipping hooks -- Claude must not bypass repo-mind git hooks.
if echo "$INPUT" | grep -qiE '(git[[:space:]]+commit[[:space:]]+([^&|;]*[[:space:]])?(--no-verify|-n([[:space:]]|$))|git[[:space:]]+push[[:space:]]+([^&|;]*[[:space:]])?--no-verify)'; then
  echo '{"decision": "deny", "reason": "Blocked: do not skip git hooks. Fix the lint instead. Humans may set REPO_MIND_SKIP_LINTS=1 if truly needed."}'
  exit 0
fi

echo '{"decision": "allow"}'
exit 0
