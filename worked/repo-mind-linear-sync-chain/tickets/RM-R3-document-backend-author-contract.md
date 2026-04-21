# RM-R3: Formalize backend-author contract as `documentation/adding-a-sync-backend.md`

| Field | Value |
|---|---|
| Type | recommendation |
| Severity | low |
| Status | ready |
| Source | `papers/linear-sync-chain/07-recommendations.md#R3` |
| Origin | Tranche 1 Draft |
| Created | 2026-04-21 |
| Tags | documentation, community, ecosystem, backend-extension |
| Linked | RM-F5 |

## Problem

ROADMAP targets community-contributed sync backends at Month 6. Today the contract (4 CLI verbs + 14 import names + .env convention + post-commit detection) is implicit, spread across 4 files. A community contributor cannot add a backend without reverse-engineering the pattern from `airtable_sync.py` + `linear_sync.py`.

## Proposed Solution

~500-word `documentation/adding-a-sync-backend.md` that lists:

1. The 14 import names from `ticket_parsers.py`
2. The 4 CLI verbs + argparse shape
3. The `<backend>.env` file convention + gitignore
4. The upsert semantics (idempotent, title-prefix dedup)
5. The post-commit hook's backend-detection rule
6. Reference implementations: linear_sync.py (~470 LOC GraphQL), airtable_sync.py (~475 LOC REST)

## Acceptance Criteria

- [ ] `documentation/adding-a-sync-backend.md` exists
- [ ] Referenced from CONTRIBUTING.md and from `tools/linear_sync.py` docstring
- [ ] Template `<backend>_sync.py.template` in `templates/` directory

**Confidence:** —
