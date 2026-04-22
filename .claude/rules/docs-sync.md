# Docs-sync rule

Some files move together. When one changes, its sibling must change in the same commit (pre-commit advisory via `post-edit.sh`) or in the same PR (CI gate -- Tier 3, not yet built).

## Trigger-target mapping

| Trigger (file changed)          | Target (must also update)                                     | Why                                              |
| ------------------------------- | ------------------------------------------------------------- | ------------------------------------------------ |
| `skills/*/SKILL.md`             | `log.md` (add skill-change note)                              | Skills are the product; log is the changelog.    |
| `tools/mcp_server/**`           | `ARCHITECTURE.md` (MCP section) if tool shape changed         | Public tool contract.                            |
| `install.sh`                    | `README.md` Install section AND `GETTING_STARTED.md`          | Install is the first-run path.                   |
| `engagement-template/**`        | `log.md` (add entry)                                          | Template shape drives every new engagement.      |
| First 50 lines of `README.md`   | PR must carry `public-surface` label                          | Hero text is version-locked.                     |

## Enforcement levels

1. **Local advisory** -- `post-edit.sh` prints a stderr nudge when Claude edits a trigger file. Does not block.
2. **Pre-commit advisory** -- sibling agent's `lint_docs_sync.py` can warn during `git commit` (if wired). Does not block.
3. **CI gate (Tier 3, planned)** -- GitHub Action checks that the PR changeset satisfies the mapping, or carries the right label. Blocks merge.

## Escape hatches

- If the trigger change genuinely does not need the target (e.g., whitespace-only skill edit), add a note in the PR body: `docs-sync: skip -- whitespace only`. A human reviewer confirms.
- The `skill-change-noted` label on a PR tells CI the `log.md` update was intentionally deferred to a follow-up. Use sparingly.

## Not covered here

Cross-repo sync (repo-mind → a consumer's vendored copy) is out of scope. When we ship to npm / PyPI, the package is the contract; consumers track versions, not paths.

## E004 -- root markdown not in allowlist

Blocking. Only these markdown files are permitted at repo root:

`README.md, ARCHITECTURE.md, GETTING_STARTED.md, ROADMAP.md, PLAN.md, TODO.md, log.md, CLAUDE.md, CONTRIBUTING.md`

New markdown must live in a subdirectory (`docs/`, `worked/`, `internal/`, etc.). The root is a contract surface -- every file a stranger sees when they land on the GitHub page is accounted for.

Fix: move the new file into the appropriate subdirectory, or extend the allowlist in `tools/lints/lint_root_allowlist.py` via a separate PR that explains the addition.
