# .github/

GitHub-specific configuration for repo-mind. This directory is read by
GitHub itself (Actions, repo settings, templates), not by end users.

## What lives here

### `workflows/lint.yml`

Mirror of the local `.githooks/pre-commit` hook, run at the PR stage.
Closes the governance gap where local hooks only protect a maintainer's
laptop: if a contributor has not run `git config core.hooksPath .githooks`,
their PR still gets rejected here on the same rule set.

Triggers:

- `pull_request` (opened, synchronize, reopened) — every PR commit
- `push` to `main` and `development` — direct pushes to shared branches

Two jobs:

1. `lints` (blocking) — runs the four hard lints:
   - `lint_no_emoji.py` (E001)
   - `lint_marketing_smell.py` (E002)
   - `lint_secrets.py` (E003)
   - `lint_root_allowlist.py` (E004)

   Any failure fails the job and blocks the PR (assuming branch
   protection is configured in repo settings to require this check).

2. `ai-smell` (advisory) — runs `lint_ai_smell.py` (W001-W004).
   Has `continue-on-error: true` on both the job and the step, so
   warnings surface in the Actions log but do not block the PR. This
   matches the soft-lint design in `tools/lints/`.

## Related files elsewhere in the repo

- `.githooks/pre-commit` — the local mirror of `workflows/lint.yml`.
- `tools/lints/` — the lint scripts themselves. Editing rule behaviour
  happens there, not here.
- `CONTRIBUTING.md` — how to enable the local hooks.
