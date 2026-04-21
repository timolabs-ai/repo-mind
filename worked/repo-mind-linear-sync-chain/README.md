# worked/repo-mind-linear-sync-chain

**Target:** `timolabs-ai/repo-mind` — the Linear sync chain
**Pinned SHA:** `b39cab9` (2026-04-21)
**Stage:** **Full factory tranche** (not just a survey) — 8-section paper produced by `/build-llm-wiki` ran against repo-mind's own source. First dogfood run.

This folder is inspectable evidence that the repo-mind factory actually produces the kind of paper it claims to produce. Unlike `../keycloak-spi/` (survey pass only, no full tranche), this is the real output of a complete 7-step cycle on a codebase the operator knows cold.

**Why dogfooding matters:** every finding below can be independently verified because you can read the exact source files the paper cites. If any claim is wrong, it's instantly visible. None of the findings were pre-written; they emerged from the factory's Survey + Check + Draft steps.

## Files

| File | What it is |
|---|---|
| `papers/linear-sync-chain/00-abstract.md` … `08-references.md` | The 8-section Karpathy paper (7,038 words) |
| `tickets/RM-F1..F6.md` | One ticket per finding with severity, status, acceptance criteria |
| `tickets/RM-R1..R3.md` | One ticket per recommendation |
| `POSTMORTEM.md` | The factory's reflection — measured cost block, skill deltas, open questions |
| `domain-prime.md` | The memory file written at Survey §1a (domain vocabulary) |
| `KB-MAP.canvas` | Obsidian Canvas — visual map of the engagement |
| `PINNED_SHA.txt` | The exact commit at which every citation resolves |

## Findings (6) — headline

| # | Severity | Confidence | Headline |
|---|---|---|---|
| F1 | high | EXTRACTED 0.98 | GraphQL variable typing bug (`String!` vs `ID!`) — silent correctness bug, caught by smoke-test, fixed in `9eac87d` |
| F2 | medium | INFERRED 0.85 | Three-tier parse/dispatch/sync decomposition is load-bearing (each tier has different failure semantics) |
| F3 | medium | EXTRACTED 0.95 | Upsert dedup uses title-prefix because Linear's Issue type has no `externalId` — fragile if humans edit titles |
| F4 | medium | EXTRACTED 1.00 | `fcntl.flock` on `.ticket-lock` — safe multi-terminal; implicit POSIX-only dependency undocumented |
| F5 | low | INFERRED 0.85 | Backend substitution is a 14-name import contract — clean but accidentally so |
| F6 | informational | EXTRACTED 0.98 | `clip(s, limit)` parameterized — backends pass their own description caps |

## Recommendations (3)

- **R1** — Ship a GraphQL typing test suite against Linear's introspection endpoint to prevent F1-class regressions
- **R2** — Document the `LINEAR_STATE_MODE=create|reuse` tradeoff in `GETTING_STARTED.md`
- **R3** — Formalize the backend-author contract as `documentation/adding-a-sync-backend.md`

## Cost (measured)

- **Wall-clock:** 12 minutes (Survey → Check → Draft → Stress-test → POSTMORTEM)
- **Paper:** 7,038 words across 9 section files
- **Lint:** 0 W5 warnings; every Finding has a confidence tier + score in declared range
- **Stress-test:** 3/3 questions answerable from paper alone

See `POSTMORTEM.md` for the full cost block + skill deltas proposed for Tranche 2.

## Reproduce

```bash
# 1. Clone repo-mind at the pinned SHA
git clone https://github.com/timolabs-ai/repo-mind.git
cd repo-mind
git checkout b39cab9

# 2. Spot-check F1 (the fixed GraphQL typing bug)
git show 9eac87d:skills/onboard-codebase/engagement-template/tools/linear_sync.py | grep -E '\$teamId: '
# expected: all $teamId occurrences declared ID!

# 3. Verify the three cluster files exist at cited line counts
wc -l skills/onboard-codebase/engagement-template/tools/{linear_sync,ticket_parsers,orchestrator}.py
# expected: 326 ticket_parsers.py / 769 linear_sync.py / 711 orchestrator.py

# 4. Lint the Findings
python3 skills/build-llm-wiki/lint/lint-findings.py worked/repo-mind-linear-sync-chain/papers/linear-sync-chain/05-findings.md
# expected: 6 Finding(s), clean ✓

# 5. Run the factory yourself (to produce your own tranche against this or another codebase)
./install.sh
cd /path/to/your-codebase
claude
/onboard-codebase .
/build-llm-wiki .
```

## What this tranche deliberately did NOT do

- **Full Interview step** — compressed into "flag open questions for human review" because this was a solo dogfood run. See POSTMORTEM §"Open questions."
- **Token instrumentation** — workflow delta proposed for Tranche 2.
- **Cross-cluster synthesis** — SYNTHESIS.md doesn't fire until Tranche ≥ 3.
- **Push to Linear** — operator chose to keep this tranche git-only; findings live as markdown tickets, not Linear issues. Running `tools/linear_sync.py push` from the engagement root would reproduce them in Linear if desired.

This is what a Tranche 1 output looks like for repo-mind. Tranche 2 will run against a different cluster (engagement-template-wiring candidate) and validate the compounding claim with real measurements.
