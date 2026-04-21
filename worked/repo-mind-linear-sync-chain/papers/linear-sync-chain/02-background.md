---
paper: linear-sync-chain
section: background
order: 2
audience: client
status: draft
last_updated: 2026-04-21
---

# 2. Background

Prior state before the Linear sync chain existed, and the constraints that shaped it.

## 2.1 The original Airtable-only world (pre-2026-04-21)

`repo-mind`'s engagement template shipped a single sync backend: `tools/airtable_sync.py`. It mirrored three git-backed data types (Tickets, Decisions, Memory) into three Airtable tables, triggered by a `.githooks/post-commit` hook on any change under `tickets/` or `memory/`. Push-only in v1; edits in Airtable would be overwritten by the next commit.

Airtable worked as a cockpit — a team could filter, sort, tag, and view. But teammates couldn't *work* issues in it: no workflow states, no priorities, no comments, no assignments. It was a reporting surface, not a workflow tool. Every user interaction still had to happen in git + markdown, with Airtable as a passive read-only mirror.

## 2.2 What Linear offers that Airtable did not

Linear is GraphQL-native and workflow-native: Issues have states, priorities, labels, assignees, comments, projects, and cycles. A team member can triage, assign, comment on, and close an Issue inside Linear's UI — the interactions that Airtable required them to do via git commit.

This shifted the constraint: markdown stays as source of truth (git wins any conflict), but the team-side workflow moves to where teams already work.

## 2.3 The architectural problem the cluster solves

Given git-as-truth + Linear-as-view + push-only, the chain has three distinct concerns that could not be bundled into one module without breaking testability:

1. **Parse** — convert markdown (with YAML frontmatter for memory, meta-tables for tickets) into a neutral dict. Must work offline, no network, no API keys.
2. **Dispatch** — decide *when* to push (on which commits, for which files) and *where* to push (Linear or Airtable, or skip silently if neither is configured).
3. **Sync** — actually talk to Linear (GraphQL POST + rate limit + auth + upsert-by-title-prefix + graceful error).

Each concern has different failure modes and lifetimes. Parse errors block the commit (pre-commit hook validates); dispatch errors log and continue (post-commit hook is advisory); sync errors are logged but non-fatal (the commit is already landed).

## 2.4 Rationale preserved in code (author-written)

The rationale-grep pass across the cluster surfaced 4 meaty comments. Each documents a design choice that wouldn't be obvious from reading the surrounding code:

- `linear_sync.py:63-71` — **State-strategy rationale**: *"create (default) — add 6 repo-mind-specific workflow states. Gives clean semantic separation but clutters the team's board if it already has other states. reuse — map onto Linear's 5 default states. No new states created. Some statuses share a Linear state (in-review + in-progress both → In Progress)."* Documents why there are two modes + which compromise `reuse` accepts.

- `linear_sync.py:96` — **Default choice rationale**: *"Default: create (back-compat with earlier docs). Tests set LINEAR_STATE_MODE=reuse."* Signals that the default exists for historical reasons; recommended practice (reuse) is what tests use.

- `orchestrator.py:132` — **Atomicity rationale**: *"do atomic ticket allocation + commit + push"* — inside a `with TicketLock()` block. Names the invariant: the three steps run as one unit under flock, otherwise concurrent `/new` commands would race on ID allocation.

- `orchestrator.py:392` — **Hook-avoidance rationale**: *"avoid doubling the API call (the hook already ran by the time [we reach this branch])"* — documents that when `orchestrator.py new` commits a ticket, the post-commit hook has *already* pushed to Linear, so the orchestrator's explicit `_run_cockpit push` must not fire again. Prevents a double-push race.

**Gap noted:** no `# WHY:` / `# HACK:` formal markers. All 4 hits are prose comments >50 chars matching design-intent vocabulary. A future POSTMORTEM could recommend adopting a formal marker convention.

## 2.5 Stakeholders

- **The engagement operator** (the user running `/build-llm-wiki`) — writes tickets via `orchestrator.py new`, trusts the chain to sync them.
- **The engagement team** (other humans reviewing findings in Linear) — consumes the mirror, doesn't interact with git directly.
- **Future backend authors** (hypothetical — who might add Jira, Notion, Slack sync) — depend on `ticket_parsers.py` as the canonical parse primitive.

No single stakeholder touches the full chain. The architecture's job is to make each edge sound without forcing any single stakeholder to understand all three tiers.
