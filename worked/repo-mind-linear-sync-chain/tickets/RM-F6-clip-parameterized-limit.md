# RM-F6: `clip(s, limit)` parameterized — backends pass their own description-length caps

| Field | Value |
|---|---|
| Type | finding |
| Severity | informational |
| Status | resolved |
| Source | `papers/linear-sync-chain/05-findings.md#F6` + `tools/ticket_parsers.py:107-112` |
| Origin | Tranche 1 Draft |
| Created | 2026-04-21 |
| Tags | parameterization, backend-agnostic, reuse |
| Linked | RM-F5 |

## Problem

(Finding, no problem — documents a small but load-bearing design choice.) `ticket_parsers.clip(s, limit)` takes the max-length as a kwarg instead of a backend-specific constant. Linear passes 40K; Airtable 95K. A third backend with different limits drops in without touching the parser module.

## Evidence

`tools/ticket_parsers.py:107-112` — signature `clip(s: str, limit: int) -> str`. All three `parse_*(path, *, clip_limit=95_000)` parsers take kwarg; `linear_sync.py:441` overrides to LINEAR_DESC_LIMIT=40_000.

## Proposed Solution

No action — documented as an exemplar of backend-agnostic parameterization. Preserve under refactoring.

## Acceptance Criteria

- [x] Documented in paper
- [ ] Pattern referenced in RM-R3's backend-contract doc

**Confidence:** EXTRACTED · **Score:** 0.98
