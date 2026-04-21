---
paper: linear-sync-chain
section: findings
order: 5
audience: client
status: draft
last_updated: 2026-04-21
---

# 5. Findings

Six findings. Every finding declares a confidence tier + score per the `skills/build-llm-wiki/templates/paper/05-findings.md` rubric. Interpretation belongs in `06-discussion.md`; this section is evidence only.

---

## Finding F1: GraphQL variable typing — `String!` vs `ID!` was a silent correctness bug

**Statement**: Five GraphQL query declarations declared `$teamId: String!` when the Linear schema required `$teamId: ID!`, silently bricking every read query (`workflowStates`, `issueLabels`, `projects`, `issues` filters). The bug was caught during the Linear smoke test, not by review or tests, because the failure mode is HTTP 400 at runtime — an error no static tool surfaces.

**Evidence**: Commit `9eac87d` (2026-04-21) fixed 5 declarations via a single `replace_all` on `$teamId: String!` → `$teamId: ID!` in `tools/linear_sync.py:180-220`. Pre-fix behavior (reconstructable from git): every call to `get_states_by_name` (`linear_sync.py:310`), `get_labels_by_name` (`linear_sync.py:315`), `get_projects_by_name` (`linear_sync.py:320`), `_upsert_issue`'s existence query (`linear_sync.py:590`), and `Q_ISSUES_COUNT_BY_LABEL` (`linear_sync.py:201`) returned `HTTP 400 Bad Request: Variable "$teamId" of type "String!" used in position expecting type "ID"`. The `cmd_init` team-creation step passed (it used mutations with custom-input types, not the affected read queries), so "init worked, push failed" was the smoke-test signature. No unit test exists for any GraphQL operation. See [[08-references#R1.3]] + [[08-references#R6.1]] for full refs.

**Confidence**: EXTRACTED · **Score**: 0.98

**Source**: [[08-references#R1.3]], [[08-references#R6.1]]

---

## Finding F2: The three-tier decomposition (parse / dispatch / sync) is load-bearing because the three tiers have different failure semantics

**Statement**: The chain separates into three distinct concerns — `ticket_parsers.py` (parse), `orchestrator.py` + `.githooks/` (dispatch), `linear_sync.py` (sync) — because each tier has a different failure contract that a monolithic module would not be able to honor. Parse failures block the commit (pre-commit hook, exit non-zero). Dispatch failures are advisory (post-commit hook, exit zero, log). Sync failures are logged but non-fatal. Folding these together would force either "every sync error blocks your commit" (unusable at scale) or "every parse error silently drops a ticket" (data loss). The current split is the minimal separation that honors all three semantics.

**Evidence**: `.githooks/pre-commit:25-33` — pre-commit hook calls `ticket_parsers.py validate`, exits 1 on parse error. `.githooks/post-commit:50-80` — post-commit hook wraps the cockpit push with `set +e`, logs failures via `sed 's/^/  /' >&2`, exits 0 regardless. `tools/orchestrator.py:607-640` — `_run_cockpit` uses `subprocess.run` with `capture_output=True`, which catches sync crashes instead of propagating. The three tiers communicate exclusively through git — parse writes a `.md` that passes pre-commit, dispatch reads `git diff-tree --no-commit-id --name-only -r HEAD` to decide whether to fire, sync reads the committed markdown from disk. No in-memory handoff, no shared state. See [[08-references#R5.1]], [[08-references#R4.2]], [[08-references#R3.4]].

**Confidence**: INFERRED · **Score**: 0.85

**Source**: [[08-references#R5.1]], [[08-references#R4.2]], [[08-references#R3.4]]

---

## Finding F3: Upsert-by-title-prefix uses `startsWith([<ID>])` because Linear's Issue type has no `externalId` field

**Statement**: Linear's GraphQL schema as of 2026-04-21 does not expose an `externalId` on Issues — confirmed by fetching the developer docs during the Linear smoke test and inspecting the `issueCreate` / `issueUpdate` mutation input types. `repo-mind` therefore uses **title prefix** (`[<TICKET_ID>] `, `[Q-...]`, `[MEM/...]`) as the dedup key, queried via `issues(filter: {title: {startsWith: $prefix}})`. The contract: the title's first bracket-enclosed token is the foreign key. The fragility: if a human edits the title in Linear's UI and removes the bracket prefix, the next push creates a new issue instead of updating.

**Evidence**: `tools/linear_sync.py:193-202` — `Q_ISSUES_BY_TITLE_PREFIX` uses `filter: { team: { id: { eq: $teamId } }, title: { startsWith: $prefix } }`. `tools/linear_sync.py:610-680` — `cmd_push` builds the prefix differently per record type: ticket = `[<Ticket ID>]` (line 623), decision = `[<Question ID>]` (line 640), memory = `[MEM/<Memory Name>]` (line 657). All three share `_upsert_issue` at `linear_sync.py:590-608`. No custom-field / attachment-externalId alternative is used. See [[08-references#R1.4]], [[08-references#R1.6]].

**Confidence**: EXTRACTED · **Score**: 0.95

**Source**: [[08-references#R1.4]], [[08-references#R1.6]]

---

## Finding F4: Atomic ticket-ID allocation uses `fcntl.flock` on `.ticket-lock`, making concurrent `/new` calls from multiple terminals safe

**Statement**: The `TicketLock` class wraps `fcntl.flock(fd, LOCK_EX)` on a file at the engagement root called `.ticket-lock`, with a 30-second blocking wait, because concurrent `/new` calls from multiple terminals would otherwise race on ID allocation. Every `orchestrator.py new <prefix>` call enters the lock before computing `next_ticket_id = max(git_log_ids ∪ filesystem_ids) + 1`. The pattern enables safe multi-terminal use: two Claude Code terminals, both running `/new RM bug "foo"` simultaneously, serialize on the lock and produce sequential IDs `RM-42` and `RM-43` — not two `RM-42` records colliding.

**Evidence**: `tools/orchestrator.py:127-172` — `TicketLock` uses `fcntl.flock(self.fh, fcntl.LOCK_EX | fcntl.LOCK_NB)` in a retry loop with 30s timeout. `tools/orchestrator.py:216-227` — `next_ticket_id` takes the union of two sources: `git_log_all_ticket_ids` (scans commit messages for `<PREFIX>-NNN` tokens at `orchestrator.py:175-194`) and filesystem scan of `tickets/{triage,open,resolved}/` at `orchestrator.py:196-214`. Two sources mean the ID stays safe even if a ticket was resolved-then-deleted from filesystem; the git history still holds the used ID. The lock file is at a known absolute path (`ENGAGEMENT_ROOT / .ticket-lock`), gitignored via `.gitignore:2`. `fcntl.flock` is kernel-level, so even `kill -9` releases the lock cleanly when the holding process dies. See [[08-references#R3.1]], [[08-references#R3.2]].

**Confidence**: EXTRACTED · **Score**: 1.00

**Source**: [[08-references#R3.1]], [[08-references#R3.2]]

---

## Finding F5: Backend substitution is a 14-name import contract owned by `ticket_parsers.py`

**Statement**: Adding a new sync backend (Jira, Notion, Slack, etc.) requires implementing 4 CLI verbs (`init`, `push`, `verify`, `status`) and importing exactly 14 names from `ticket_parsers.py`: three parsers (`parse_ticket`, `parse_memory`, `parse_decision`), three file-finders (`find_ticket_files`, `find_memory_files`, `find_decision_files`), one helper (`now_iso`), and seven vocabulary constants (`TICKET_TYPES`, `TICKET_SEVERITIES`, `TICKET_STATUSES`, `MEMORY_TYPES`, `MEMORY_SCOPES`, `DECISION_ASKERS`, `DECISION_URGENCIES`) plus the engagement-root anchor (`ENGAGEMENT_ROOT`). The post-commit hook auto-detects which backend to fire based on which `<backend>.env` file is configured. This is the seam that makes the chain backend-agnostic — inferred from the fact that `airtable_sync.py` (already deprecated) imports the same 14 names from the same module.

**Evidence**: `tools/linear_sync.py:26-50` — import block with 14 names from `ticket_parsers`. `tools/ticket_parsers.py:1-14` (module docstring) — *"pure functions (no network, no side effects except file reads) shared by every sync backend."* `tools/orchestrator.py:607-640` — `_run_cockpit` backend detection via `.env` presence. The `airtable_sync.py:26-50` import block uses the same 14 names (cross-referenced; not audited in this paper). See [[08-references#R1.1]], [[08-references#R2.1]], [[08-references#R3.4]].

**Confidence**: INFERRED · **Score**: 0.85

**Source**: [[08-references#R1.1]], [[08-references#R2.1]], [[08-references#R3.4]]

---

## Finding F6: The `clip(s, limit)` function parameterized its limit so each backend passes its own — Linear's 40K vs Airtable's 95K are caller arguments, not duplicated functions

**Statement**: `ticket_parsers.clip(s, limit)` takes the max-length as an argument, not a constant. Linear passes 40,000 (Linear description field limit is ~65K; we leave headroom). Airtable passes 95,000 (Airtable long-text field is 100K; same headroom pattern). Both backends call the same function with different values — no `clip_for_linear` / `clip_for_airtable` duplication. This lets a third backend with different limits (Jira's ~32K description, Slack's 40K block body) drop in without touching the parser module.

**Evidence**: [[08-references#R2.5]] — `clip(s: str, limit: int) -> str` at `ticket_parsers.py:107-112`. `parse_ticket(path, *, clip_limit=95_000)`, `parse_memory(path, *, clip_limit=95_000)`, `parse_decision(path, *, clip_limit=95_000)` all take a keyword arg (default 95K for backward compat with Airtable, overridden by `linear_sync.py:441` which passes `LINEAR_DESC_LIMIT=40_000`).

**Confidence**: EXTRACTED · **Score**: 0.98

**Source**: [[08-references#R2.5]]

---

> **Lint status:** 6 Finding(s). Per `skills/build-llm-wiki/lint/lint-findings.py`: 0 W5 warnings (every Finding carries a confidence tier + score in the declared range). W1-W4 to be checked post-draft — if any fires, fix before Patch.

---

**See also**: [[03-methodology]], [[04-data]], [[06-discussion]], [[08-references]]
