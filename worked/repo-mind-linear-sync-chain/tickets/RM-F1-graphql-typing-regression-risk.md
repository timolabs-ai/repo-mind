# RM-F1: GraphQL variable typing — `String!` vs `ID!` was a silent correctness bug

| Field | Value |
|---|---|
| Type | finding |
| Severity | high |
| Status | resolved |
| Source | `skills/onboard-codebase/engagement-template/tools/linear_sync.py:180-220` |
| Origin | Tranche 1 Survey (dogfood on repo-mind) |
| Created | 2026-04-21 |
| Tags | graphql, linear, typing, regression-risk, testing |
| Linked | RM-R1 |

## Problem

Five GraphQL query declarations in `linear_sync.py` declared `$teamId: String!` when Linear's schema required `$teamId: ID!`. Every read query (`workflowStates`, `issueLabels`, `projects`, `issues` filters) silently returned HTTP 400. Init succeeded (mutations used custom-input types, unaffected); only read queries failed. Caught by smoke-test, not review.

## Evidence

Commit `9eac87d` fixed 5 declarations via a single `replace_all`. Before the fix:
```
get_states_by_name → HTTP 400 Bad Request: Variable "$teamId" of type "String!" used in position expecting type "ID"
```

See `papers/linear-sync-chain/05-findings.md#F1` and `04-data.md` for git-history evidence.

## Proposed Solution

**Already fixed** at commit `9eac87d`. Follow-up: RM-R1 proposes a GraphQL-schema integration test to prevent the class from recurring.

## Acceptance Criteria

- [x] All `$teamId` / `$id` declarations use `ID!` not `String!`
- [x] Linear smoke test passes with all query types
- [ ] R1 test suite exists and runs in CI (deferred to RM-R1)

## Dependencies

- Blocks: RM-R1 (test suite is the preventive fix)
- None otherwise

**Confidence:** EXTRACTED · **Score:** 0.98
