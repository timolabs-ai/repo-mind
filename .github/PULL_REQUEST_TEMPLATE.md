<!-- Thanks for contributing. Fill every section; empty sections slow down review. -->

## Summary

- 
- 
- 

## Why

<!-- 1-2 sentences on motivation. What problem does this solve? -->

## Type of change

- [ ] `feat` — new feature
- [ ] `fix` — bug fix
- [ ] `docs` — documentation only
- [ ] `refactor` — no behavior change
- [ ] `test` — tests only
- [ ] `ci` — CI/tooling
- [ ] `chore` — maintenance

## Public surface impact

- [ ] Touches `README.md` first 50 lines
- [ ] Touches `install.sh`
- [ ] Touches `skills/**/SKILL.md` top-level contract
- [ ] Touches `tools/mcp_server/**` public API
- [ ] Touches `package.json`, `pyproject.toml`, `LICENSE`

<!-- If any box is checked, add the `public-surface` label. A maintainer will re-review those sections. -->

## Docs sync

- [ ] Changes to `skills/**` include an entry in `log.md` OR the `skill-change-noted` label is applied
- [ ] Changes to `tools/**` or `install.sh` update `README.md` / `ARCHITECTURE.md` / `GETTING_STARTED.md` as needed OR the `docs-ok` label is applied

## Self-check (run before opening PR)

- [ ] `python3 tools/lints/lint_no_emoji.py <files>` passes on touched markdown
- [ ] `python3 tools/lints/lint_marketing_smell.py <files>` passes
- [ ] `bash tools/lints/test-hooks.sh` passes if you changed `.githooks/` or lint scripts
- [ ] No `Co-Authored-By: Claude` in any commit message

## How tested

<!-- 2-4 lines describing what you ran and what you checked. -->

## Breaking changes

<!-- "none" or a short list. -->
