---
paper: linear-sync-chain
section: references
order: 8
audience: internal
status: draft
last_updated: 2026-04-21
---

# 8. References

Every `file:LINE-LINE` cited in this paper. Verified at commit `b39cab9` of `timolabs-ai/repo-mind`.

## Source files

### R1 — `skills/onboard-codebase/engagement-template/tools/linear_sync.py`

- `R1.1` — **`LinearClient` class** (`linear_sync.py:120-156`) — GraphQL stdio client; rate limit 0.05s between calls; auth header `Authorization: <API_KEY>` (no `Bearer` prefix, Linear-specific).
- `R1.2` — **State-strategy toggle** (`linear_sync.py:63-113`) — `STATUS_TO_STATE_CREATE` + `STATUS_TO_STATE_REUSE` dicts + `_select_state_map(env)`. Env var `LINEAR_STATE_MODE` selects.
- `R1.3` — **GraphQL variables** (`linear_sync.py:158-260`) — 13 named operations; all `$teamId` / `$id` parameters declared `ID!`.
- `R1.4` — **`_upsert_issue` upsert logic** (`linear_sync.py:590-608`) — title-prefix dedup: `issues(filter: {team: {id: {eq: $teamId}}, title: {startsWith: $prefix}}, first: 50)`; if found, `issueUpdate`; else `issueCreate`.
- `R1.5` — **`cmd_init`** (`linear_sync.py:326-405`) — team creation → workflow states (if create mode) → labels → engagement project. Idempotent.
- `R1.6` — **`cmd_push`** (`linear_sync.py:610-680`) — parses tickets/decisions/memory; per-category dispatch to `_ticket_input`/`_decision_input`/`_memory_input`; upsert loop; counts + error report.
- `R1.7` — **Severity → priority mapping** (`linear_sync.py:59-61`) — `critical`→1, `high`→2, `medium`→3, `low`→4.
- `R1.8` — **`engagement_project_name`** (`linear_sync.py:287-298`) — `LINEAR_PROJECT_NAME` env override, else cwd basename, else ENGAGEMENT_ROOT name.

### R2 — `skills/onboard-codebase/engagement-template/tools/ticket_parsers.py`

- `R2.1` — **Backend-agnostic module docstring** (`ticket_parsers.py:1-14`) — "pure functions (no network, no side effects except file reads) shared by every sync backend".
- `R2.2` — **`parse_ticket`** (`ticket_parsers.py:160-190`) — regex-driven meta-table + section extraction; emits neutral dict keyed by human-readable field names.
- `R2.3` — **`parse_memory`** (`ticket_parsers.py:192-218`) — frontmatter-driven; falls back to file mtime for `created`.
- `R2.4` — **`parse_decision`** (`ticket_parsers.py:220-247`) — subset of ticket structure; IST→UTC datetime shift in `to_iso_datetime`.
- `R2.5` — **`clip(s, limit)`** (`ticket_parsers.py:107-112`) — caller passes limit; Linear uses 40K, Airtable uses 95K. Same function, different argument.
- `R2.6` — **`cmd_validate`** (`ticket_parsers.py:294-312`) — CLI entrypoint for pre-commit hook (`python3 ticket_parsers.py validate`).

### R3 — `skills/onboard-codebase/engagement-template/tools/orchestrator.py`

- `R3.1` — **`TicketLock` class** (`orchestrator.py:127-172`) — `fcntl.flock` LOCK_EX with 30s timeout on `.ticket-lock` at repo root. Multi-terminal safety invariant.
- `R3.2` — **`next_ticket_id`** (`orchestrator.py:216-227`) — `max(git_log_ids ∪ filesystem_ids) + 1`. Two-source dedup.
- `R3.3` — **`git_log_all_ticket_ids`** (`orchestrator.py:175-194`) — reads commit history for `<PREFIX>-NNN` tokens; complements filesystem scan in case tickets were deleted but their IDs shouldn't be reused.
- `R3.4` — **`_run_cockpit`** (`orchestrator.py:607-640`) — backend dispatcher. Prefers `linear_sync.py` if `linear.env` is configured, else `airtable_sync.py`. Subprocess call. Advisory; non-blocking on failure.
- `R3.5` — **`sync_cmd`** (`orchestrator.py:482-531`) — full chain: commit staged → `_run_cockpit push` → git push origin.
- `R3.6` — **`status_cmd`** (`orchestrator.py:533-605`) — engagement snapshot: git state, ticket counts per prefix, last triage age, optional cockpit verify.

### R4 — `skills/onboard-codebase/engagement-template/.githooks/post-commit`

- `R4.1` — **Trigger regex** (line 51) — `^(tickets/|memory/)` matches any file under those dirs. Cockpit push fires only when ticket/memory content changed.
- `R4.2` — **Linear preferred, Airtable fallback** (lines 55-80) — checks for `linear_sync.py` + `linear.env` presence first; falls back to Airtable only if Linear isn't configured.

### R5 — `skills/onboard-codebase/engagement-template/.githooks/pre-commit`

- `R5.1` — **Parser validation** (lines 25-33) — calls `ticket_parsers.py validate` if present, else `airtable_sync.py status`. Blocks commit on parse errors.
- `R5.2` — **Credential pattern scan** (lines 47-61) — regex across staged hunks: `pat[...]`, `ghp_`, `sk-`, `lin_api_`, private keys, AWS keys. Blocks on match.
- `R5.3` — **`*.env` guard** (lines 35-41) — `tools/linear.env` or `tools/airtable.env` staged → commit rejected with unstage instruction.

### R6 — Commit history

- `R6.1` — Commit `9eac87d` — *"fix(linear): ID! vs String! typing bug + add LINEAR_STATE_MODE toggle"* — the 2026-04-21 fix for R1.3. **Historical; no longer reproducible after this commit.**
- `R6.2` — Commit `4a6be8b` — *"feat: Linear integration as default cockpit (replaces Airtable)"* — original introduction of the sync chain.

## Related material

- `ai_knowledge_base/SCHEMA.md` — the registry/graph shapes this sync chain ships into a Linear Project, once populated (not populated in this tranche).
- `skills/build-llm-wiki/workflow.md` — Draft §6 documents that ai_knowledge_base is the structured-data parallel of this paper's prose.
