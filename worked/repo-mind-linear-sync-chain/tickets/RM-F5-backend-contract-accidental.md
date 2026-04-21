# RM-F5: Backend contract is a 14-name import list — clean but accidentally so

| Field | Value |
|---|---|
| Type | finding |
| Severity | low |
| Status | ready |
| Source | `papers/linear-sync-chain/05-findings.md#F5` + `tools/linear_sync.py:26-50` + `tools/ticket_parsers.py:1-14` |
| Origin | Tranche 1 Draft |
| Created | 2026-04-21 |
| Tags | architecture, backend-extension, contract, refactoring-risk |
| Linked | RM-R3 |

## Problem

A new backend (Jira, Slack, Notion) must implement 4 CLI verbs + import 14 names from `ticket_parsers.py`. The contract is clean but not documented; it's the accidental outcome of extracting parsers from `airtable_sync.py` during commit `9eac87d`. One refactor adding a `linear_sync`-specific helper into `ticket_parsers.py` would break the symmetry.

## Evidence

Paper §6.5 + F5 evidence. `linear_sync.py:26-50` and (cross-referenced) `airtable_sync.py:26-50` import the same 14 names.

## Proposed Solution

Formalize the contract in `documentation/adding-a-sync-backend.md`. — handled by RM-R3.

## Acceptance Criteria

- [ ] Contract documented in `documentation/adding-a-sync-backend.md` (RM-R3)
- [ ] Lint check added that flags any import from `ticket_parsers` outside the documented 14-name set (optional, future)

**Confidence:** INFERRED · **Score:** 0.85
