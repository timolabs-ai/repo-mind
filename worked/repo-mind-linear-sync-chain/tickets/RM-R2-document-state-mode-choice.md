# RM-R2: Document `LINEAR_STATE_MODE=create|reuse` tradeoff in GETTING_STARTED.md

| Field | Value |
|---|---|
| Type | recommendation |
| Severity | medium |
| Status | ready |
| Source | `papers/linear-sync-chain/07-recommendations.md#R2` |
| Origin | Tranche 1 Draft |
| Created | 2026-04-21 |
| Tags | documentation, linear, onboarding, operator-experience |
| Linked | RM-F3 |

## Problem

The README labels Linear integration as "optional" but doesn't explain that the first real decision a new operator faces has two valid answers with unambiguous consequences. Default (`create`) adds 5 workflow states to the team — wrong default for most teams sharing a Linear workspace with other work.

## Proposed Solution

Add ~150 words to `GETTING_STARTED.md` §Linear setup: name both modes, state the tradeoff, recommend `reuse` for shared teams and `create` for dedicated teams. Point at the smoke-test (TIM team, `reuse` mode) as the reference example.

## Acceptance Criteria

- [ ] GETTING_STARTED.md explains `create` vs `reuse` tradeoff
- [ ] README Linear section recommends reading that doc before first `init`
- [ ] Example linear.env.example clarified with a comment

**Confidence:** —
