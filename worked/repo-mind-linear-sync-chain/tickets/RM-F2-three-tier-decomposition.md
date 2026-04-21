# RM-F2: Three-tier decomposition (parse / dispatch / sync) is load-bearing

| Field | Value |
|---|---|
| Type | finding |
| Severity | medium |
| Status | resolved |
| Source | `papers/linear-sync-chain/05-findings.md#F2` + `.githooks/pre-commit:25-33` + `.githooks/post-commit:50-80` + `tools/orchestrator.py:607-640` |
| Origin | Tranche 1 Draft |
| Created | 2026-04-21 |
| Tags | architecture, separation-of-concerns, git-hooks, failure-semantics |
| Linked | RM-F5, RM-R3 |

## Problem

(Finding — no problem to fix.) Documents that the three-tier split is intentional and load-bearing. Each tier has a different failure contract: parse blocks the commit, dispatch is advisory, sync is non-fatal. Monolithic alternatives would collapse the failure semantics.

## Evidence

Three communication channels, all git-mediated (not in-memory). See paper §5 F2.

## Proposed Solution

No action — this is the documented rationale for why the three files exist. Preserve the contract under refactoring.

## Acceptance Criteria

- [x] Documented in `papers/linear-sync-chain/05-findings.md#F2`
- [ ] Referenced in future CONTRIBUTING.md (per RM-R3)

**Confidence:** INFERRED · **Score:** 0.85
