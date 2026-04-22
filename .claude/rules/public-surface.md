# Public surface

"Public surface" means: the set of files a stranger on the internet can see, install, or import. A routine PR should not be able to change what the rest of the world sees.

## What counts as public surface

- `README.md` -- the landing page. First 50 lines especially.
- `install.sh` -- the one-line install path.
- `LICENSE` -- legal.
- `package.json`, `pyproject.toml` -- package manifests.
- Any file exported to npm / PyPI (list: TBD -- populated when the first release cuts).
- `tools/mcp_server/` top-level API -- the MCP tool contract a consumer binds to.
- `skills/*/SKILL.md` top-level contract -- the name, description, and argument shape Claude Code reads.

## The rule

Any PR that touches a public-surface file requires the `public-surface` PR label. The label is applied by the maintainer (Mahesh) when the PR is reviewed. Hooks can only nudge; the label is the gate.

## What the label means in practice

- At least one human read the change with public-surface eyes on.
- Voice-and-prose rules were re-checked for README / SKILL.md changes.
- For `install.sh`: a fresh-clone smoke test was run.
- For `package.json` / `pyproject.toml`: the version bump is intentional and semver-correct.

## What is NOT public surface

- `internal/` -- gitignored; private strategy.
- `worked/**` -- append-only evidence runs. Visible on GitHub but not a consumer contract.
- `case-studies/**` -- long-form write-ups. Prose-only.
- `tools/lints/**` -- enforced internally; consumer-invisible.
- `.claude/`, `.githooks/` -- project governance; visible but not a contract.

## Tier 3 enforcement (planned)

A GitHub Action will check the PR changeset against the public-surface file list. If any match, the Action verifies the `public-surface` label is present. Missing label blocks merge. Not built yet.

## E003 -- credential literal detected

Blocking. `lint_secrets.py` scans text files for credential patterns: `DEFAULT_ENCRYPTION_KEY`, `PRIVATE_KEY=`, `AWS_SECRET`, `AWS_ACCESS_KEY_ID`, `api_key="..."`, `password="..."`, PEM blocks, `token="..."`, `sk-...` (OpenAI), `xox[abp]-...` (Slack), `ghp_...` (GitHub PAT).

Escape hatches:

- Inline opt-out on the line: `# repo-mind:allowed-credential-literal` (or `//` variant).
- Filename matches `*.example`, `*example*.env`, `*.template`.
- For `*.md` files: the word `example` or `placeholder` appears within 200 characters of the match.
- Files under `worked/**`.

Fix: move the literal to a `.env` file (gitignored), a `*.example` file, or annotate with the inline opt-out when the literal is intentional (a fake value used in a doc, for example).
