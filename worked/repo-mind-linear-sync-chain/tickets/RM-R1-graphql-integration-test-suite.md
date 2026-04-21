# RM-R1: Ship a GraphQL typing test suite

| Field | Value |
|---|---|
| Type | recommendation |
| Severity | high |
| Status | ready |
| Source | `papers/linear-sync-chain/07-recommendations.md#R1` |
| Origin | Tranche 1 Draft |
| Created | 2026-04-21 |
| Tags | testing, graphql, ci, prevention |
| Linked | RM-F1 |

## Problem

The linear-sync chain ships zero unit tests and zero integration tests. F1 (the `String!`/`ID!` typing bug) existed for a full dev cycle between introduction (`4a6be8b`) and fix (`9eac87d`); it was caught by human smoke-testing, not by any automated check.

## Proposed Solution

Ship `tests/test_linear_graphql_types.py` — a minimal harness that runs every named GraphQL operation against Linear's introspection endpoint and asserts the variable types match the schema.

Reference shape:

```python
# tests/test_linear_graphql_types.py
import linear_sync

def test_all_operations_validate_against_schema(schema):
    for name in dir(linear_sync):
        if name.startswith(("Q_", "M_")):
            query = getattr(linear_sync, name)
            errors = schema.validate(query)
            assert not errors, f"{name}: {errors}"
```

Does NOT require a real API key at the unit-test level — Linear's schema is publicly introspectable.

## Acceptance Criteria

- [ ] `tests/test_linear_graphql_types.py` exists and lints all 13 operations
- [ ] CI (GitHub Actions) runs the tests on every PR
- [ ] A regression of F1 (changing `$teamId` back to `String!`) fails the test
- [ ] Documented in `CONTRIBUTING.md` as "required check" for PRs touching `linear_sync.py`

## Dependencies

- Blocked by: CONTRIBUTING.md + GitHub Actions setup (also not yet done — this is the first test in the repo)

**Confidence:** (not a finding — this is a recommendation derived from F1 at INFERRED 0.85)
