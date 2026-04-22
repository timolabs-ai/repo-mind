# Commit conventions

## Format

`<type>: <imperative description>`

Types: `feat, fix, docs, refactor, chore, test, ci`.

Subject line under 72 chars. Imperative mood ("add X", not "added X"). Lowercase after the colon.

Example: `docs: rung 1 reframe -- YC-style hero`

## Body

Wrap at 72 chars. Explain why, not what (the diff already shows what).

Blank line between subject and body. Blank line before any footer.

## No Claude co-author footer

Do not add `Co-Authored-By: Claude` or any variant. Enforced by the `commit-msg` git hook. The project is a solo author dogfooding Claude Code; the footer is noise and clutters the log.

## No amending published commits

Once a commit is pushed, it is history. Do not `git commit --amend` to rewrite it. Make a new commit that fixes the issue. `fix: correct typo in README` is fine; rewriting yesterday's commit is not.

Local-only commits that have not been pushed may be amended freely.

## One logical change per commit

A commit that touches a skill, a lint, and the README is three commits. Split them.

If you are mid-refactor and need to save state, use a branch and squash at PR time rather than shipping a ten-line "wip" commit to `main`.

## Common types, short guide

- `feat` -- new capability a user can observe (new skill, new MCP tool, new CLI flag).
- `fix` -- bug fix. Reference the symptom in the subject.
- `docs` -- README, ROADMAP, ARCHITECTURE, SKILL.md prose.
- `refactor` -- no behavior change; code reshaped.
- `chore` -- tooling, configs, .gitignore, .claude/, .githooks/.
- `test` -- tests added or fixed.
- `ci` -- GitHub Actions or other pipeline config.

## E005 -- no Claude co-author footer

Blocking. Enforced by the `commit-msg` git hook. The check scans the commit message for `Co-Authored-By: Claude`, `Co-authored-by: Claude`, `Generated with Claude Code`, and `Generated with [Claude`. If any match, the commit is rejected.

Fix: remove the footer from the commit message and retry. repo-mind is a solo project dogfooding Claude Code; the attribution is noise and clutters the log. See the "No Claude co-author footer" section above for full rationale.
