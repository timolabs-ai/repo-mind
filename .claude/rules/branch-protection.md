# Branch protection

Three-tier branching model. Simple, enforceable, friendly to drive-by contributors.

## Branches

- `main` -- ships to npm / PyPI. Every commit on `main` is a candidate release.
- `development` -- integration branch. Feature PRs land here first; `main` catches up on release.
- `feature/*`, `fix/*`, `refactor/*`, `docs/*`, `chore/*` -- working branches. Merge to `development` via PR.

## Protections

### `main`

Configure in GitHub repo settings -> Branches -> Branch protection rules. Enable:

- Require a pull request before merging.
- Require approvals: 1.
- Require status checks to pass before merging (once CI exists).
- Require branches to be up to date before merging.
- Do not allow bypassing the above settings.
- Restrict pushes that create matching branches: allow nobody to push directly.
- Block force pushes.
- Block deletions.

### `development`

Same as `main`, except:

- Required approvals: 0 or 1 (Mahesh's call; default 1 while the project is solo+contributor).

### `feature/*` etc.

No protection. Free-for-all on your own fork or branch. Push, rebase, force-push your own branch as you like.

## Promotion flow

- Feature branch -> PR -> `development`.
- On release: PR from `development` -> `main`. Never fast-forward a feature branch straight to `main`.
- Tag on `main` after merge: `v0.x.y`. Tag triggers the release workflow (Tier 3, not yet built).

## Branch naming

Conventional prefix, kebab-case after the slash. Examples:

- `feature/mcp-server-grep-tool`
- `fix/install-sh-macos-path`
- `docs/rung-1-hero-reframe`
- `chore/claude-hooks-layer`

Prefix is optional for solo work but required for PRs to `development`.

## How to enforce

GitHub UI: Settings -> Branches -> Add branch protection rule. One rule per pattern (`main`, `development`). Check the boxes listed above. Save.

Document the final checkbox state in a follow-up commit to this file so future maintainers know the intended configuration.
