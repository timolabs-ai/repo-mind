---
paper: linear-sync-chain
section: methodology
order: 3
audience: internal
status: draft
last_updated: 2026-04-21
---

# 3. Methodology

How this paper was produced. Every step reproducible at commit `b39cab9` of `timolabs-ai/repo-mind`.

## Scope

Three source files totaling **1806 LOC**:

| File | LOC | Role |
|---|---|---|
| `skills/onboard-codebase/engagement-template/tools/linear_sync.py` | 769 | GraphQL client + 4 CLI verbs + state-strategy toggle |
| `skills/onboard-codebase/engagement-template/tools/ticket_parsers.py` | 326 | Backend-agnostic parsers (pure functions) |
| `skills/onboard-codebase/engagement-template/tools/orchestrator.py` | 711 | Ticket allocator + triage + sync dispatcher |

Plus 2 supporting files (the `.githooks/` pair that triggers the chain):

- `.githooks/post-commit` (85 LOC) — cockpit push on ticket/memory changes
- `.githooks/pre-commit` (64 LOC) — parser validation + credential scan

## Tools used

- **Repomix** — `.mcp.json` configured at repo root; `.repomixignore` excludes `case-studies/`, `presentations/`, `worked/`, `documentation/`, `knowledgebase/`, `_private/`, `internal/` plus the Python template exclusions (virtualenvs, bytecode, IDE metadata).
- **No JavaLens** — this is Python; we rely on Claude Code's native `Grep`, `Glob`, `Read` plus Repomix packs for cross-file structure. Check 2 signal: dependency-count instead of type-hierarchy.
- **`grep` rationale pass** — `grep -nE '(# |// )(WHY|NOTE|HACK|XXX|FIXME|HISTORY|TODO): '` across the 3 cluster files. Returned 0 formal `# WHY:` comments; fell back to a broader "meaningful comments" pass (>50 chars, containing design-intent vocabulary) which surfaced 4 hits.
- **Git log** — `git log --oneline` + `git show 9eac87d` to capture the Finding F1 regression history.
- **Confidence-tier lint** — `python3 ~/.claude/skills/build-llm-wiki/lint/lint-findings.py 05-findings.md` passed W5 (every Finding carries a tier + score in the declared range).

## Decisions

### Cluster selection (Survey §1c → Check 2)

Selected by user at the Confirm gate (dogfood run on a codebase the user knows cold). Alternatives considered:

- `engagement-template-wiring` — how the template directory gets copied/customized during `/onboard-codebase` Step 7. Deferred — overlaps with skill-level survey, not tool-level.
- `skill-scaffolder-chain` — the 9-step flow of `/onboard-codebase` as a control-flow object. Deferred — higher abstraction level; worth a second tranche.

Final pick: **`linear-sync-chain`** — three tools in `skills/onboard-codebase/engagement-template/tools/` that chain from "git commit containing ticket/memory changes" → "Linear Issue exists and is up to date." Tight scope, real architectural decisions, historical bug (the `String!`/`ID!` typing issue) caught during smoke test — good signal for the "papers surface real findings" test.

### Reading strategy

- **Repomix-packed initial read** (Survey Draft §1) — one pass over the full 1806 LOC as a Repomix pack. Captures inter-file symbol flow.
- **Per-file targeted reads** — followed by `Read` calls per finding on specific line ranges cited.
- **Git-history context** — `git log --oneline` + `git show <sha>` on 4 commits touching these files.

### Confidence-tier assignment

Per `skills/build-llm-wiki/templates/paper/05-findings.md` rubric:

- **EXTRACTED** (0.95–1.00) — literal observation that a reviewer can re-run the grep or open the file at the cited LINE and see the finding. Assigned when the finding is directly in code: F1, F4, F6 (partial).
- **INFERRED** (0.60–0.90) — cross-reference across 2+ sources or connects code structure to design intent. Assigned when an architectural claim sits on top of code evidence: F2, F3, F5.
- **AMBIGUOUS** — none this tranche. All flagged uncertainties were resolved to INFERRED during Draft.

### What was not done

- **No new runtime tests.** The `linear_sync.py` smoke test done earlier today (actual TIM-1 Issue creation) counts as prior evidence but was not re-run for this paper.
- **No cross-backend diff.** `airtable_sync.py` (the legacy backend) is mentioned in R4.2 but not audited for this cluster. A future tranche could compare the two sync engines.
- **No generated-registry data.** The `ai_knowledge_base/registry/*.json` files in this engagement are empty-scaffolds — no Python stack-pack exists yet to populate them.

## Reproducibility

```bash
# 1. Clone repo-mind at the pinned commit
git clone https://github.com/timolabs-ai/repo-mind.git
cd repo-mind
git checkout b39cab9

# 2. Verify the 3 cluster files exist at cited line ranges
wc -l skills/onboard-codebase/engagement-template/tools/{linear_sync,ticket_parsers,orchestrator}.py
# expected: 769  ticket_parsers.py / 326  linear_sync.py / 711  orchestrator.py

# 3. Spot-check F1 (the fixed typing bug) via git history
git show 9eac87d:skills/onboard-codebase/engagement-template/tools/linear_sync.py | grep -E '\$teamId: '
# expected: all $teamId occurrences declared ID! (post-fix)

# 4. Run the confidence-tier lint on 05-findings.md
python3 ~/.claude/skills/build-llm-wiki/lint/lint-findings.py papers/linear-sync-chain/05-findings.md
# expected: 6 Finding(s), 0 W5 warning(s)
```

The paper's claims are anchored against the pinned SHA; any `file:LINE-LINE` reference in `05-findings.md` resolves on a fresh clone + checkout.
