> **Note for humans:** This file is an orientation card used by Claude Code when an agent opens the repo. It's a concise index of project state + governance rules. For human-readable contribution guidance, see [CONTRIBUTING.md](./CONTRIBUTING.md) instead. You can skip this file.

# repo-mind -- project card for Claude Code

**One-line:** `repo-mind` makes any codebase AI-queryable. Two skills ship: `/onboard-codebase` (installs the KB layer) and `/build-llm-wiki` (produces 8-section papers).

## Tech stack

Python 3 (tools/, lints/); Bash (install.sh, .githooks/, .claude/hooks/); Markdown (skills/, docs/).

## Module structure

- `skills/` -- two Claude Code skills (`onboard-codebase`, `build-llm-wiki`). Skills are the product.
- `tools/` -- Python runtime helpers consumed by the skills (`mcp_server/`, `validator/`, `exporter/`, `lints/`).
- `knowledgebase/`, `documentation/` -- internal reference material, not shipped.
- `worked/` -- **append-only** evidence runs on real codebases (dogfood + OSS targets).
- `case-studies/` -- long-form write-ups of worked examples.
- `.claude/` -- project-level Claude settings + hooks + rules.
- `.githooks/` -- git-level enforcement; wired via `git config core.hooksPath .githooks`.

## Governance rules (READ before making changes)

- [`.claude/rules/voice-and-prose.md`](./.claude/rules/voice-and-prose.md) -- public-doc voice rules; enforced by `lint_no_emoji`, `lint_marketing_smell`, advised by `lint_ai_smell`.
- [`.claude/rules/commit-conventions.md`](./.claude/rules/commit-conventions.md) -- commit message format. No Claude co-author footer.
- [`.claude/rules/docs-sync.md`](./.claude/rules/docs-sync.md) -- which doc files move together.
- [`.claude/rules/public-surface.md`](./.claude/rules/public-surface.md) -- what counts as public; extra review required.
- [`.claude/rules/branch-protection.md`](./.claude/rules/branch-protection.md) -- main/development/feature model.
- [`CONTRIBUTING.md`](./CONTRIBUTING.md) -- human-facing contributor guide.

## Automated enforcement

- **Git hooks** (`.githooks/pre-commit`, `.githooks/commit-msg`) -- block emoji, secrets, Claude co-author footer, unknown root .md. Wire via `git config core.hooksPath .githooks`. Skip hatch: `REPO_MIND_SKIP_LINTS="<reason>"` (reason must be at least 10 chars; logged to `.git/skipped-lints.log`).
- **Claude hooks** (`.claude/hooks/`) -- deny dangerous Bash, nudge on public-surface edits.
- **CI** (`.github/workflows/lint.yml`) -- mirrors the pre-commit lints (E001-E004) on PR + push to `main`/`development`; separate advisory job for ai-smell warnings (W001-W004).

## Files to avoid reading unless needed

- `worked/**` -- heavy; read only the specific path the user mentions.
- `internal/` -- gitignored, may contain unshipped strategy.
- `case-studies/**` -- draft-state, not authoritative.

## When in doubt

- Plan mode first for non-trivial work.
- Critique my framing before agreeing.
- Terse responses; read the diff yourself.
- No Claude co-author footer.
