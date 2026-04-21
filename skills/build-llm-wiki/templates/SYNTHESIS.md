# Three-layer synthesis: {{ENGAGEMENT_NAME}}

*What happens when operational docs, archaeological papers, and tracked tickets exist for the same codebase — and all three are accessible to both humans and AI.*

> Draft this document **after Tranche 3** has completed. Cross-paper synthesis has no signal with <3 papers. Refresh after every subsequent tranche.

---

## Executive summary

The `{{CODEBASE_NAME}}` codebase has {{N_LAYERS}} documentation layers, each serving a different purpose:

1. **Layer 1 — Operational docs** (`../ai_documentation/`): {{N_DOC_FILES}} markdown files describing **how the system works**. Written by the team. Answers: *"How do I build, operate, and debug this?"*

2. **Layer 2 — KB papers** (`papers/`): {{N_PAPERS}} Karpathy-style archaeological papers with {{N_FINDINGS}} evidence-backed findings. Written by AI + human review. Answers: *"What's broken, what's fragile, and what should we fix?"*

3. **Layer 3 — Tickets** (`tickets/`): {{N_TICKETS}} tracked items in git + cockpit (Linear), each linked to a paper finding. Answers: *"What do we do next, in what order, and how do we know it's done?"*

4. **Layer 4 — Structured KB** (`../ai_knowledge_base/`): registries + graphs + patterns that AI agents query. Answers: *"Where is X?"* in 100 tokens.

**Individually**, each layer has blind spots. **Combined**, they produce a complete risk surface that no single layer can provide alone.

---

## Layer 1: operational docs — what they cover, what they miss

### What they cover

<!-- Factory fills in: a table of doc files grouped by category, with a one-line summary of each. Template:

| Category | Files | What's documented |
|---|---|---|
| Architecture | ARCHITECTURE.md | Module layout, subsystems, data-access patterns |
| Security | SECURITY.md | Auth flow, encryption, audit trail |
| …         | …         | …                                            |

-->

### What they miss

The docs describe the **intended state** — how things are supposed to work. They do not:

<!-- Factory fills in: 5-8 bullets naming specific gaps that papers uncovered. Template:
- Identify <finding from paper 1 that docs never flagged>
- Flag <broken-but-documented thing from paper 2>
- Measure <structural debt from paper 3>
- Track <coverage gap from paper 4>
- Surface <dependency issue from paper 5>
-->

**Layer 1 is a map of the territory. It does not mark the minefields.**

---

## Layer 2: papers — what {{N_PAPERS}} tranches found

### Engagement metrics

| Paper | Tranche | Words | Findings | Recs | Critical |
|---|---|---|---|---|---|
{{TRANCHE_METRICS_ROWS}}
| **Total** | | **{{TOTAL_WORDS}}** | **{{N_FINDINGS}}** | **{{N_RECOMMENDATIONS}}** | **{{N_CRITICAL}}** |

### Cross-paper patterns (emergent)

The following patterns surfaced only when looking across multiple papers — no single paper would have caught them:

<!-- Factory prompts the operator to write this section. Template shape:

### Pattern 1: <name>

**Where it appears:** Papers T1, T2, T5 (cite wiki-link each).

**What it is:** <one-paragraph description>.

**Why it matters:** <what this cross-cutting pattern implies for architectural decisions, not yet in any single paper's Recommendations section>.

**Cited in tickets:** <which tickets map to it>.

### Pattern 2: …
### Pattern 3: …
-->

---

## Layer 3: tickets — state of the action list

| Status | Count | Severity breakdown |
|---|---|---|
{{TICKET_STATUS_ROWS}}

Tickets are the mechanism the engagement uses to track what's next. Every finding + recommendation from every paper becomes (or should become) a ticket. The ticket is the contract: "this thing, assigned to this person, done by this date, verified by this check."

Linear mirror (if configured): team `{{LINEAR_TEAM_KEY}}`, project `{{LINEAR_PROJECT_NAME}}`.

---

## Layer 4: structured KB — what agents query

- **Registry:** {{N_ENDPOINTS}} endpoints · {{N_ENTITIES}} entities · {{N_SERVICES}} services · {{N_QUERIES}} queries
- **Graphs:** module-dependencies, service-call-graph, entity-relationships{{CROSS_CUT_GRAPH_NOTE}}
- **Patterns:** {{N_PATTERNS}} canonical pattern files
- **Traces:** {{N_TRACES}} end-to-end flows

Agents that consult the KB before grepping save ~80% of their context budget and cite `file:LINE-LINE` for every claim.

---

## Where the layers agree — consensus risk surface

<!-- Factory prompts the operator: list 3-7 findings that are corroborated by all three layers (doc, paper, KB anchor). These are the highest-confidence items and should top any fix-first list. -->

---

## Where the layers diverge — discovery surface

<!-- Factory prompts the operator: list 2-5 cases where:
- Docs say X, but papers + KB say Y.
- Papers flag a concern that docs never mention.
- KB shows a dependency that neither docs nor papers discuss.

These are the places where the docs are stale, or the code has drifted, or the team's mental model hasn't caught up. Follow-up ticket candidates. -->

---

## What to fix first — the prioritization

Based on the above, the recommended fix-first queue is:

1. **{{PRIORITY_1}}** — cited in papers {{P1_PAPERS}}; ticket(s) {{P1_TICKETS}}.
2. **{{PRIORITY_2}}** — cited in papers {{P2_PAPERS}}; ticket(s) {{P2_TICKETS}}.
3. **{{PRIORITY_3}}** — cited in papers {{P3_PAPERS}}; ticket(s) {{P3_TICKETS}}.

Rationale: consensus-layer findings (above) ranked by severity. The full ticket list lives in `tickets/open/`.

---

## What to re-run and when

- **Regenerate `../ai_knowledge_base/`:** after every merge to main. Automated.
- **Re-read docs:** annual. Stale docs are worse than no docs.
- **Add a tranche:** when a cluster feels fragile or opaque, or on a planned cadence (e.g. quarterly). Each new tranche updates this synthesis.
- **Refresh this SYNTHESIS document:** after every new tranche lands.

---

## Pointers

- Back to: [[GUIDED-TOUR]] · `KB-MAP.canvas` (open in Obsidian) · `../ai_showcase/index.html`
- Next action: pick a paper from [[GUIDED-TOUR]] or start a new tranche with `/build-llm-wiki .`.

*Last updated: {{LAST_UPDATED}} · Tranches: {{N_PAPERS}} · Factory: [repo-mind]({{REPO_MIND_URL}})*
