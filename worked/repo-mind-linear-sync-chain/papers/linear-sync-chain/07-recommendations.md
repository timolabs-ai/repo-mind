---
paper: linear-sync-chain
section: recommendations
order: 7
audience: client
status: draft
last_updated: 2026-04-21
---

# 7. Recommendations

Three recommendations, prioritized by leverage. Each links back to the Finding(s) that motivated it.

---

## R1 — Ship a GraphQL typing test suite to prevent F1-class regressions

**Motivated by**: F1

**What**: A minimal integration-test harness that runs every `_graphql` query against Linear's introspection endpoint and asserts the declared variable types match the schema. One test per named operation in `linear_sync.py` (13 operations today). Does not require a real API key at the unit-test level — Linear's schema is publicly introspectable.

**Rough shape** (not yet implemented):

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

**Why leverage**: the F1 bug existed for a full dev cycle between commit `4a6be8b` (introduction) and `9eac87d` (fix). Caught by human smoke-test. A one-time ~2 hour investment in a test suite prevents the entire class of silent typing regressions going forward. Also — this is the only place a recommendation "just adopt CI" is directly cheapest; every other test in the cluster is expensive because it needs a real Linear workspace.

**Timeline**: next tranche (1 day of work). Block the "third public-OSS case study" milestone on this — strangers running the factory shouldn't have to discover typing bugs ahead of us.

**Severity**: high.

---

## R2 — Document the `LINEAR_STATE_MODE` choice explicitly in `GETTING_STARTED.md`

**Motivated by**: F3 (the state-strategy rationale is in code; a first-time operator won't read `linear_sync.py:63-113`)

**What**: Add ~150 words to `GETTING_STARTED.md` §Linear setup:

- Name both modes (`create` vs `reuse`).
- State the tradeoff: `create` gives clean semantics but clutters a shared team's board with 5 new states; `reuse` maps onto Linear defaults but collapses `in-review` + `in-progress`.
- Recommend `reuse` for teams sharing a Linear workspace with other work; `create` for a dedicated team.
- Point at the smoke-test example: on the TIM team (existing shared team), we used `reuse` — 0 new states added, only labels + project.

**Why leverage**: the README currently labels the Linear integration as "optional" but does not explain that the first real decision the operator faces has two valid answers with unambiguous consequences. Without the doc, the default (`create`) adds 5 workflow states to whichever team the operator picked — which is the wrong default for most teams.

**Timeline**: today — 20 min.

**Severity**: medium.

---

## R3 — Formalize the backend-author contract as `documentation/adding-a-sync-backend.md`

**Motivated by**: F5

**What**: A ~500-word doc under `documentation/` listing the exact contract a new sync backend must honor:

1. The 14 names to import from `ticket_parsers.py`.
2. The 4 CLI verbs (`init`, `push`, `verify`, `status`) and their expected argparse shape.
3. The `.env` file convention (`<backend>.env.example` + `<backend>.env` gitignored).
4. The upsert semantics (idempotent, title-prefix dedup).
5. The post-commit hook's detection rule (presence of `tools/<backend>_sync.py` + `tools/<backend>.env` not containing placeholder).
6. A pointer to `linear_sync.py` as the reference implementation and a note that it's ~470 LOC of GraphQL + ~300 LOC of dispatch; a non-GraphQL backend (Jira REST, Slack Block Kit) should be shorter.

**Why leverage**: the ROADMAP targets "community-contributed stack-packs" at Month 6. Today, a community contributor cannot add a backend because the contract is implicit (spread across `airtable_sync.py` + `linear_sync.py` + `orchestrator.py` + `.githooks/post-commit`). Writing it down is a prerequisite for community contributions to land. Also — writing the contract forces us to notice any accidental coupling that breaks the contract (e.g. an orchestrator that special-cases Linear vs Airtable beyond the env-check).

**Timeline**: Month 2 (aligned with the "first community stack-pack" milestone).

**Severity**: low for correctness, high for ecosystem growth.

---

## Recommendations deferred / considered-and-rejected

- **Use `attachment.externalId` for upsert dedup instead of title prefix** (would address F3's fragility). Rejected for v1 because attachments require a separate mutation per issue (2× the API calls), and Linear's `attachment.externalId` is documented but behavior is less-tested than title-based filters. Revisit if F3's fragility actually bites a real engagement.

- **Collapse `orchestrator.py sync` + `orchestrator.py new` + the post-commit hook into a single `git hook`** (simplify dispatch). Rejected because the three code paths exist for the three different user flows (manual ticket creation, manual sync-up, automatic on-commit), and merging them would couple failure modes in a way F2 argues against.

- **Adopt `# WHY:` / `# HACK:` formal markers in the cluster's comments** (would make the rationale-grep richer in future tranches). Deferred — good hygiene but low-leverage; most existing comments already document intent in prose.
