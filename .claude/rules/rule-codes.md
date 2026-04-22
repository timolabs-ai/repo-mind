# Rule codes

Every repo-mind lint emits a rule code. This page is the index; click a code to jump to the full rule.

## Blocking rules (E-codes)

| Code | What it catches | Lint script | Full rule |
| ---- | --------------- | ----------- | --------- |
| E001 | Emoji characters in markdown prose | `tools/lints/lint_no_emoji.py` | [voice-and-prose.md#E001](./voice-and-prose.md#E001) |
| E002 | Marketing-smell word from the blocklist (see the full rule for the word list) | `tools/lints/lint_marketing_smell.py` | [voice-and-prose.md#E002](./voice-and-prose.md#E002) |
| E003 | Credential literal detected (API keys, PEM blocks, tokens) | `tools/lints/lint_secrets.py` | [public-surface.md#E003](./public-surface.md#E003) |
| E004 | Root markdown file not in the allowlist | `tools/lints/lint_root_allowlist.py` | [docs-sync.md#E004](./docs-sync.md#E004) |
| E005 | Claude co-author footer in commit message | `tools/lints/lint_no_claude_coauthor.py` | [commit-conventions.md#E005](./commit-conventions.md#E005) |

## Advisory rules (W-codes)

| Code | What it catches | Lint script | Full rule |
| ---- | --------------- | ----------- | --------- |
| W001 | Em-dash density above 5 per 100 words | `tools/lints/lint_ai_smell.py` | [voice-and-prose.md#W001](./voice-and-prose.md#W001) |
| W002 | AI-phrase sentence openers (`Let's dive`, `In conclusion`, etc.) | `tools/lints/lint_ai_smell.py` | [voice-and-prose.md#W002](./voice-and-prose.md#W002) |
| W003 | Triadic stacks (`X, Y, and Z`) more than twice in a paragraph | `tools/lints/lint_ai_smell.py` | [voice-and-prose.md#W003](./voice-and-prose.md#W003) |
| W004 | `Not just X, but Y` structure more than twice in a file | `tools/lints/lint_ai_smell.py` | [voice-and-prose.md#W004](./voice-and-prose.md#W004) |

## Enforcement

Blocking rules (E-codes) cause the lint to exit with status `1`; the pre-commit hook or CI job fails until the violation is removed or a documented escape hatch is applied.

Advisory rules (W-codes) cause the lint to exit with status `0` by default. Pass `--strict` to `lint_ai_smell.py` to promote warnings to errors (exit `1`).
