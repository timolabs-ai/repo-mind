# tools/

Runtime helpers used by the `/build-llm-wiki` skill. Absorbed 2026-04-21 from the standalone `repo-brain` project.

## Contents

### `mcp_server/`

FastMCP stdio server exposing 11 query tools over the wiki knowledge base:
`kb_search`, `kb_find_endpoint`, `kb_find_model`, `kb_find_service`, `kb_find_query`, `kb_get_pattern`, `kb_get_trace`, `kb_get_gotchas`, `kb_health`, `kb_feedback`, `kb_feedback_report`.

Run from an engagement root:

```bash
python -m skills.build-llm-wiki.tools.mcp_server
```

Installed into a project's `.mcp.json` by `/onboard-codebase`.

### `validator/`

Six-check knowledge-base validator:

1. Structural integrity (registry/graphs JSON parseable)
2. Freshness (SLA: warn >14d, fail >30d)
3. Count drift detection (registry vs. filesystem)
4. Referential integrity (sampled file path existence)
5. Curated content completeness (patterns/, traces/, annotations/)
6. Index sync (index.json consistency)

Plus `feedback.py` (MCP query logging) and `health.py` (visual dashboard).

Called by the `/kb-lint` slash command or standalone:

```bash
python -m skills.build-llm-wiki.tools.validator /path/to/engagement
```

### `exporter/`

Renders the wiki into multi-format AI-context files:

- `AGENTS.md` — the AAIF standard (Claude Code, Copilot, Cursor, Codex, Cline, Roo, Gemini, Aider)
- `CLAUDE.md` — Claude-specific with `@imports`
- `.cursor/rules/llm-wiki.mdc` — Cursor native
- `.github/copilot-instructions.md` — GitHub Copilot

Stack-agnostic section headings swap per `stack-packs/<stack>/labels.yml` (e.g. "Controllers" for Spring, "Routers" for FastAPI, "Views" for Django).

```bash
python -m skills.build-llm-wiki.tools.exporter --format all
```

## History

Originally built as the standalone `github.com/timolabs-ai/repo-brain` Python package. As repo-mind became the primary product (see `DIRECTION.md` in the factory root), these runtime helpers were absorbed into the skill they serve. The standalone `repo-brain` repo is now a stub pointing here.
