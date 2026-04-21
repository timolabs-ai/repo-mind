# ai_knowledge_base — Schema & Conventions

> Template shipped by the `build-llm-wiki` skill. Replace `<codebase-specific>` placeholders when the factory runs. Do not commit this template file verbatim into an engagement; the factory writes a codebase-specific version.

## Purpose

This knowledge base is a **structured, queryable, code-grounded map** of `<codebase-name>`. It is designed to be consumed by AI agents (Claude Code, Cursor, Codex, any tool that reads AGENTS.md/CLAUDE.md) alongside human developers.

It follows the Karpathy LLM Wiki pattern: **raw sources stay immutable, the KB is compiled from code, and lint operations keep it fresh.**

## Directory structure

```
ai_knowledge_base/
├── SCHEMA.md                  # This file — conventions, naming, operations
├── HOW-TO-USE.md              # User manual — "read this file for this question"
├── index.json                 # Master index of all KB entries
├── feedback.jsonl             # Append-only learning log (user / agent feedback)
│
├── registry/                  # Auto-generated code inventories (NEVER hand-edit)
│   ├── endpoints.json         # All HTTP/API handlers: path, method, params, return type, file:line
│   ├── entities.json          # All data entities: table / collection, fields, keys, filters, file:line
│   ├── services.json          # All services/modules: interface, impl, dependencies, methods, file:line
│   ├── queries.json           # All named queries (SQL/ORM/NoSQL): name, entity, source file:line
│   └── config-map.json        # Config keys (env vars, properties files) mapped to consuming code
│
├── graphs/                    # Auto-generated dependency maps (NEVER hand-edit)
│   ├── module-dependencies.json     # Inter-module import/require graph
│   ├── service-call-graph.json      # Which service calls which
│   ├── entity-relationships.json    # Foreign keys, associations, composition
│   └── <cross-cut>-flow.json        # Per-engagement: a cross-cutting concern worth mapping
│                                    # (e.g. request-id-flow, auth-context-flow, transaction-flow)
│
├── traces/                    # Human-curated end-to-end request traces
│   └── <scenario-slug>.md     # One file per meaningful scenario
│
├── patterns/                  # Canonical code patterns — "do it this way in this codebase"
│   └── <pattern-name>.md      # One file per pattern (controller, service, entity, query, ...)
│
├── annotations/               # Human-curated context — the "why" layer
│   ├── business-rules.md      # Domain rules that shape code
│   ├── gotchas.md             # Foot-guns, known traps
│   └── decisions.md           # Architectural decisions with date + rationale
│
├── raw/                       # Immutable source material (Karpathy pattern)
│   ├── requirements/
│   ├── tickets/
│   └── meeting-notes/
│
└── scripts/                   # KB generation and maintenance (stack-specific where noted)
    ├── generate-registry.sh   # Parse code → emit 5 registry JSON files
    ├── generate-graphs.sh     # Parse code → emit graph JSON files
    ├── lint-kb.sh             # Staleness + broken-reference checks
    ├── validate-kb.sh         # Strict validation with auto-fix mode
    ├── kb-health-report.sh    # Coverage + freshness dashboard
    ├── kb-mcp-server.py       # MCP server exposing query tools to Claude Code
    ├── pre-commit-kb-check.sh # Drift detection on code changes
    └── kb-feedback.py         # Append-only feedback ingestion
```

## Three operations

### 1. Ingest (generate)

Parse the codebase and regenerate `registry/` and `graphs/` files. Runs on every build, every merge to main, or on-demand.

```bash
./ai_knowledge_base/scripts/generate-registry.sh
./ai_knowledge_base/scripts/generate-graphs.sh
```

The extraction logic is stack-specific; see `scripts/README.md` for the per-stack extraction hooks. Stacks supported out of the box: see `../../../skills/onboard-codebase/stack-packs/`.

### 2. Query

AI agents read `index.json` to find relevant KB files, then read those files for precise context.

Typical shapes:

| Question | File to read |
|---|---|
| *"Which handler serves path X?"* | `registry/endpoints.json` |
| *"What data entity backs table Y?"* | `registry/entities.json` |
| *"What services does service Z depend on?"* | `graphs/service-call-graph.json` |
| *"Show me the full flow for scenario W"* | `traces/<scenario>.md` |
| *"What are the rules before I modify this module?"* | `annotations/business-rules.md` |
| *"What are the common mistakes to avoid?"* | `annotations/gotchas.md` |

The MCP server (`scripts/kb-mcp-server.py`) exposes these as structured tools so Claude can query without loading full JSON files into context.

### 3. Lint (heal)

Validate the KB for staleness, broken references, and missing entries. Runs weekly (via `/schedule`) or on pre-commit.

```bash
./ai_knowledge_base/scripts/lint-kb.sh       # pass/fail with details
./ai_knowledge_base/scripts/validate-kb.sh   # strict mode + auto-fix
./ai_knowledge_base/scripts/kb-health-report.sh  # dashboard
```

## File conventions

### Registry files (JSON)

- Always include `_meta` with `generated` ISO date, `totals`, and `source` field
- Use **relative file paths from repo root** (`src/...`, `app/...`, etc.)
- Entity names use the codebase's native convention — match what's in source
- When possible, include `file:line` anchors that resolve at the pinned commit SHA

Canonical shape:

```json
{
  "_meta": {
    "generated": "YYYY-MM-DDTHH:MM:SSZ",
    "totals": {"<category>": 0},
    "source": "generated by scripts/generate-registry.sh against SHA <sha>"
  },
  "<entity-type>": [ /* list of records or modules */ ]
}
```

### Trace files (Markdown)

- Title: the HTTP endpoint, business flow name, or scenario slug
- Structure: numbered steps with `file:LINE` references
- Include: request/response types, key decision points, error paths
- Format per step: `Step N: ClassOrModule.method() → path/to/file.ext:LINE`

### Pattern files (Markdown)

- One canonical example per file, heavily annotated with `// KB: ...` comments
- State: what to copy, what to customize, what NOT to change
- Reference: 2-3 actual files in the codebase that follow this pattern

### Annotation files (Markdown)

- Lead with the rule or fact
- Include **Why:** and **Impact:** lines
- Date-stamp entries (`added YYYY-MM-DD`) so staleness is visible

## Ownership

| Directory | Owner | Update method |
|---|---|---|
| `registry/` | Scripts (auto) | `generate-registry.sh` on build/CI |
| `graphs/` | Scripts (auto) | `generate-graphs.sh` on build/CI |
| `traces/` | Developers + AI | Manual write, AI-assisted updates |
| `patterns/` | Developers + AI | Manual write, reviewed on convention changes |
| `annotations/` | Developers | Manual write, reviewed quarterly |
| `raw/` | Anyone | Drop files, never edit after drop |
| `scripts/` | Developers | Updated when codebase structure changes |

## Versioning

- All KB files are committed to git alongside code
- Registry and graph files are regenerated — git diff shows what changed in each KB run
- The `_meta.generated` field in JSON files tracks when each file was last regenerated
- Stale files (>30 days without regeneration) are flagged by `lint-kb.sh` as a warning
- Stale files (>90 days) are flagged as an error (blocks merge in strict mode)

## Relationship to `papers/` and `ai_documentation/`

This KB (`ai_knowledge_base/`) is the **agent-consumable** layer — structured JSON + canonical patterns + traces, optimized for token-efficient queries by Claude Code and peers.

The sibling `papers/` directory contains **Karpathy-style 8-section analytical papers** — human-readable deep dives into specific clusters, each produced by one tranche of `/build-llm-wiki`. Papers cite the KB; the KB does not cite papers.

The sibling `ai_documentation/` directory (if present) contains **human-readable reference docs** — Architecture, Database, Deployment, Error Codes, Troubleshooting, Glossary, etc. That layer is for humans reading; this KB is for agents querying.

Three audiences, three layers, one source of truth (code + raw/).
