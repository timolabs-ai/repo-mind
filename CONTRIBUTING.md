# Contributing to repo-mind

Thanks for looking at the code. This file is the short contract between
you and the maintainers. Read it once; most of it is enforced by tooling,
so you only have to remember it when the tooling complains.

## Before you contribute

`repo-mind` is a public OSS repository; shipped artifacts land on npm and
PyPI. Two kinds of gates protect the public surface: automated (git hooks,
CI) and human (branch protection, PR review). Neither is optional.

If you're sending a patch from a fork, the hooks in `.githooks/` enable
themselves when you run `git config core.hooksPath .githooks` after
cloning. Do that first. Without it, pre-commit lints do not run locally
and you will learn about them the slow way, in CI.

## Branch model

- `main` — what ships to npm and PyPI. GitHub-protected. No direct push.
- `development` — integration branch. GitHub-protected. No direct push.
- `feature/<short-name>` — your work for a new capability.
- `fix/<short-name>` — your work for a bug fix.

Open PRs against `development`. Maintainers promote `development` to
`main` on a release cadence, not per-PR.

## Commit conventions

Imperative tense. Format: `<type>: <what>`.

Allowed types: `feat`, `fix`, `docs`, `refactor`, `chore`, `test`, `ci`.

Subject line under 72 characters. Body wrapped at 72 and explains *why*
the change exists, not *what* the diff already shows. Reference issues
by `#N` in the body.

**No `Co-Authored-By: Claude` footer and no `Generated with Claude Code`
line.** Enforced by the `commit-msg` hook. If you used an AI assistant to
draft the change, that is fine; it does not belong in the public commit
log.

## Voice and prose

README and root-level docs are written for two readers at once: a
contributor and a YC partner skimming the repo. Keep prose plain and
direct. No emoji in `.md` files outside `worked/` and `.claude/`.

The banned-word list lives in `.claude/rules/voice-and-prose.md` and is
enforced by `lint_marketing_smell.py`. It targets the usual marketing
and AI-assistant tics. If one of the banned words feels like the
clearest word for the job, it usually is not, so pick another.

## Automated checks (pre-commit)

The `pre-commit` hook runs four blocking lints against staged files.
Each prints its own violations; a commit is blocked if any fails.

- `lint_no_emoji.py` — rejects emoji characters in `.md` files.
- `lint_secrets.py` — rejects common credential patterns.
- `lint_root_allowlist.py` — rejects unlisted `.md` files at repo root.
- `lint_marketing_smell.py` — rejects the banned-word list.

A warning-only lint, `lint_ai_smell.py`, runs in CI `--strict` mode but
not in the pre-commit hook. It is informational.

If you genuinely need to bypass a lint — a rebase with thousands of vendored lines, a bulk import — set `REPO_MIND_SKIP_LINTS="<your reason>"` when you commit. The reason must be at least 10 characters. Each skip is logged to `.git/skipped-lints.log` (local, gitignored). Use sparingly; the next PR review will ask why.

## Automated checks (CI on PR)

Tier 3 CI workflows land before the first npm / PyPI release. Until then,
maintainer review is the gate. PR authors should still run the lints
locally (`python3 tools/lints/<name>.py` on the whole tree) before
requesting review.

## Public surface

These files are the user-visible contract. Changes to them get extra
scrutiny and should carry a `public-surface` label on the PR
(honor-system until CI applies it automatically):

- `README.md` — the first fifty lines especially, since that is what a
  GitHub landing view shows.
- `install.sh`
- `package.json`
- `pyproject.toml`
- `LICENSE`
- `tools/mcp_server/**`
- `skills/**/SKILL.md`

If your PR touches any of these, call it out in the description and
explain the user-visible effect.

## Secrets

Two guards, in order:

1. `lint_secrets.py` scans staged content for credential patterns and
   rejects them at pre-commit time.
2. Never commit `.env`, `*.key`, `*.pem`. Add local equivalents to
   `.gitignore` if you introduce a new kind of secret.

Escape hatch for false positives: if a line is intentionally a fake or
example credential (say, in a test fixture), mark it with the inline
comment `# repo-mind:allowed-credential-literal` on that line. The lint
honours the marker but reviewers will still look.

## Root markdown allowlist

Only these nine files may live at the repo root as `.md`:

- `README.md`
- `ARCHITECTURE.md`
- `GETTING_STARTED.md`
- `ROADMAP.md`
- `PLAN.md`
- `TODO.md`
- `log.md`
- `CLAUDE.md`
- `CONTRIBUTING.md`

Enforced by `lint_root_allowlist.py`. New top-level docs need a home
under `knowledgebase/` or `documentation/`. If you have a strong case for
a new root file, open an issue first.

## worked/ is append-only

`worked/` holds end-to-end runs that serve as evidence for how the
system behaves. Do not rewrite a past run's paper to fix a bug or polish
the narrative. Create a new worked example at a new commit SHA and leave
the old one in place. Evidence is evidence; the record of what went
wrong is more useful than a clean version of what you wish had
happened.

## Docs-sync on PR

If your PR touches any of:

- `skills/**`
- `tools/**`
- `install.sh`

then it must also touch at least one of `README.md`, `ARCHITECTURE.md`,
or `log.md`, OR carry the `docs-ok` label (a maintainer applies this
when a change is truly not doc-affecting — a refactor, a test-only
change, and so on). Tier 3 CI will enforce this; until then it is
maintainer judgment.

## Publishing

npm and PyPI publishing runs only from the `release.yml` GitHub Actions
workflow, triggered by a git tag, once Tier 3 ships. Never `npm publish`
or `twine upload` from a laptop. No exceptions. If you think you need
one, you do not.

## Need help?

Open an issue: <https://github.com/timolabs-ai/repo-mind/issues>.
