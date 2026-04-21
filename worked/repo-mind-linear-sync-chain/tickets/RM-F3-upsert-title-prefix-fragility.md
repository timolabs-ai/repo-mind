# RM-F3: Upsert dedup uses title-prefix — fragile if Linear title is hand-edited

| Field | Value |
|---|---|
| Type | finding |
| Severity | medium |
| Status | ready |
| Source | `papers/linear-sync-chain/05-findings.md#F3` + `tools/linear_sync.py:193-202,610-680` |
| Origin | Tranche 1 Draft |
| Created | 2026-04-21 |
| Tags | linear, upsert, dedup, fragility, title-prefix, externalId |
| Linked | RM-R2 (doc the contract) |

## Problem

Linear's Issue GraphQL type has no `externalId` field. repo-mind's sync uses title prefix (`[<ID>]`) as the primary key via `startsWith` filter. If a human edits the Linear issue title in the UI and removes the bracket prefix, the next push creates a duplicate instead of updating.

## Evidence

`tools/linear_sync.py:193` — Q_ISSUES_BY_TITLE_PREFIX uses `title: { startsWith: $prefix }`. Three prefix formats share `_upsert_issue`. No externalId fallback.

## Proposed Solution

Short-term: document the invariant ("don't edit the bracket prefix in Linear's UI") in README + GETTING_STARTED. — handled by RM-R2.

Long-term: migrate to `attachment.externalId` (Linear supports it on attachments). Rejected for v1 because of 2× API cost; revisit when/if fragility bites a real engagement.

## Acceptance Criteria

- [ ] Invariant documented in Linear integration section of README (RM-R2)
- [ ] Optional: attachment-externalId migration plan in a future tranche

**Confidence:** EXTRACTED · **Score:** 0.95
