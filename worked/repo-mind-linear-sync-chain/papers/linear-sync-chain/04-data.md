---
paper: linear-sync-chain
section: data
order: 4
audience: internal
status: draft
last_updated: 2026-04-21
---

# 4. Data

Measurements on the cluster at commit `b39cab9`.

## File counts

| File | LOC | Functions | Classes | GraphQL operations |
|---|---|---|---|---|
| `linear_sync.py` | 769 | 23 | 2 | **13** (Q_VIEWER, Q_TEAMS, M_TEAM_CREATE, Q_STATES, M_STATE_CREATE, Q_LABELS, M_LABEL_CREATE, Q_PROJECTS, M_PROJECT_CREATE, Q_ISSUES_BY_TITLE_PREFIX, Q_ISSUES_COUNT_BY_LABEL, M_ISSUE_CREATE, M_ISSUE_UPDATE) |
| `ticket_parsers.py` | 326 | 16 | 0 | — |
| `orchestrator.py` | 711 | 27 | 1 | — |

## Cluster dependency graph (inward edges)

Who depends on whom — observed by direct import, not runtime call graph.

| Consumer | Imports from `ticket_parsers` | Imports from `linear_sync` |
|---|---|---|
| `linear_sync.py` | yes — 14 names (including `parse_ticket`, `parse_memory`, `parse_decision`, `find_*_files`, enum constants, `ENGAGEMENT_ROOT`, `now_iso`) | — |
| `airtable_sync.py` | yes — same 14 names | — |
| `orchestrator.py` | no direct import — dispatches via subprocess to `linear_sync.py` / `airtable_sync.py` | no direct import — same subprocess dispatch |
| `.githooks/post-commit` | no direct — runs `ticket_parsers.py validate` (cli) | no direct — runs `linear_sync.py push` (cli) |
| `.githooks/pre-commit` | runs `ticket_parsers.py validate` (cli) | — |

**Observation:** `ticket_parsers.py` is the **canonical import target**. Every other file in this cluster either imports it directly or subprocesses it via CLI. This is what makes the sync chain backend-swappable.

## GraphQL surface

All 13 operations use `ID!` for ID parameters (post-fix commit `9eac87d`). Variable-type distribution:

- `ID!` (non-null ID) — 5 variable declarations
- `String!` (non-null string for payload content like titles/prefixes) — 4 variable declarations
- `IssueCreateInput!` / `IssueUpdateInput!` / `TeamCreateInput!` / `WorkflowStateCreateInput!` / `IssueLabelCreateInput!` / `ProjectCreateInput!` — 6 custom-input declarations

## Severity + priority mapping coverage

```
critical (severity) → priority 1 (urgent)   ← used for security findings
high     (severity) → priority 2            ← used for correctness bugs
medium   (severity) → priority 3 (default)  ← used for design-quality findings
low      (severity) → priority 4            ← used for informational/observations
none                → priority 0            ← used for memory files (no severity)
```

All 4 severity values have unambiguous Linear mappings; no severity collapses into another priority.

## State-strategy coverage

Two modes, selected by `LINEAR_STATE_MODE` env var:

**Mode `create` (default):** 6 new workflow states added to the team — Triage / Ready / In Progress / In Review / Resolved / Closed. One-to-one with our 6 internal statuses.

**Mode `reuse`:** map our 6 statuses onto Linear's 5 default states:

| Our status | Linear default state | Collision? |
|---|---|---|
| triage | Backlog | no |
| ready | Todo | no |
| in-progress | In Progress | no |
| in-review | In Progress | **yes — collapses with in-progress** |
| resolved | Done | no |
| closed | Canceled | no |

**One lossy collapse** (in-review + in-progress both → In Progress). Documented in code comment at `linear_sync.py:84-85`.

## Label schema

14 labels total emitted by `cmd_init`:

- 8 type labels (one per `TICKET_TYPES`): `type:bug`, `type:finding`, `type:refactor`, `type:factory-delta`, `type:skill-delta`, `type:learning`, `type:observation`, `type:question`
- 2 meta-type labels for decisions + memory: `type:decision`, `type:memory`
- 4 memory-kind labels (one per `MEMORY_TYPES`): `mem:user`, `mem:feedback`, `mem:project`, `mem:reference`

Each label shipped with a hex color derived from `TYPE_LABELS` / `MEMORY_KIND_LABELS` dicts at `linear_sync.py:102-113`.

## Upsert dedup keys (per record type)

| Record type | Title-prefix format | Linear-side primary match |
|---|---|---|
| Ticket | `[<TICKET_ID>]` (e.g. `[RM-42]`) | title `startsWith` prefix |
| Decision | `[<QUESTION_ID>]` (e.g. `[Q-20251013-001]`) | same |
| Memory | `[MEM/<name>]` | same |

All three share the `_upsert_issue` function — one match mechanism, three prefix formats.

## Rate limits

Linear caps: 5,000 requests/hour + 3M complexity points/hour for Personal API keys. Our throttle: `0.05s` between calls = max 20 req/sec = 72,000 req/hour ceiling, which is 14× the cap — **we're not the throttle**, Linear is. But the 0.05s pause is courtesy to avoid accidentally spiking on a big engagement push (a hundred tickets × 13 queries ≈ 1300 calls, which takes 65 seconds at our rate).

## Historical finding F1 — git evidence

Commit `9eac87d` (2026-04-21) fixed the GraphQL `String!`→`ID!` typing bug across 5 query declarations:

```
$ git log --oneline --follow skills/onboard-codebase/engagement-template/tools/linear_sync.py | head
b39cab9 refactor: kill /cockpit + drop 'team cockpit'
a048343 feat: adopt DMS wiki Tier A+B+C
29abb27 feat: ai_knowledge_base/ + ai_showcase/ templates
160ba0f feat: Tier 1 Graphify upgrades
9eac87d fix(linear): ID! vs String! typing bug + LINEAR_STATE_MODE toggle   ← the fix
4a6be8b feat: Linear integration as default cockpit (replaces Airtable)     ← original bug introduced
```

Time between bug introduction and fix: same-day (both on 2026-04-21). Bug was caught by the Linear smoke test (init pass succeeded, but the first read-only `peek at TIM team` query returned `HTTP 400 Bad Request: Variable "$teamId" of type "String!" used in position expecting type "ID"`).
