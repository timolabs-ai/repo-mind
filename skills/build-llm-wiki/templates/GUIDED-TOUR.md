# Guided tour — {{ENGAGEMENT_NAME}}

> Open this file in Obsidian. **Cmd+click** any `[[wikilink]]` to navigate. Use **Cmd+Shift+F** to search across all papers. Open **Graph view** (sidebar) to see how every paper connects. Or open `KB-MAP.canvas` for the visual wall-chart.

---

## What you're looking at

This is the **architectural knowledge base** for `{{CODEBASE_NAME}}` at pinned commit `{{PINNED_SHA}}`. Three Claude Code skills (`/onboard-codebase`, `/build-llm-wiki`, `/cockpit`) read the code and produced the structure in this directory: Karpathy-style papers with evidence-backed findings, tickets tracking every recommendation, a queryable JSON registry, and a polished HTML showcase. Every claim cites a specific `file.ext:LINE-LINE` anchor at the pinned SHA.

### The numbers

| Metric | Value |
|---|---|
| Papers | {{N_PAPERS}} |
| Total words | {{TOTAL_WORDS}} |
| Findings | {{N_FINDINGS}} ({{N_CRITICAL}} critical) |
| Recommendations | {{N_RECOMMENDATIONS}} |
| Tracked tickets | {{N_TICKETS}} |
| Time to produce | {{TIME_TO_PRODUCE}} |
| Factory version | `repo-mind` ({{REPO_MIND_SHA}}) |

---

## Reading order for a new teammate

1. **This file** (10 min) — you're here.
2. **[[SYNTHESIS]]** (15 min) — cross-paper patterns, only meaningful once ≥3 papers exist.
3. **`KB-MAP.canvas`** (visual, 5 min) — open in Obsidian to see the engagement as a wall-chart.
4. Pick one paper below that matches what you need to do next.

---

{{TRANCHE_SECTIONS}}

<!--
The factory fills in one block per tranche below. Template shape:

## Tranche <N> — <paper-title>

> **"<paper subtitle / headline claim>"**

<2-3 sentence hook — what this paper found, stated in non-jargon.>

**Headline findings:**
- <finding 1, one sentence, no citations in this summary — citations live in the paper>
- <finding 2>
- <finding 3>

**Read the paper:**
- [[papers/<slug>/00-abstract|Abstract]] — the 1-paragraph TL;DR
- [[papers/<slug>/05-findings|Findings (F1-F<N>)]] — the evidence with citations
- [[papers/<slug>/07-recommendations|Recommendations (R1-R<N>)]] — what to fix

**Tickets:** <PREFIX>-<first> through <PREFIX>-<last>

---
-->

## Where to go next

- **Write code.** Read [[ai_knowledge_base/patterns/]] for the canonical patterns. The MCP server (`ai_knowledge_base/scripts/kb-mcp-server.py`) lets Claude query the KB directly.
- **Run an impact analysis.** Open `ai_knowledge_base/graphs/service-call-graph.json` or ask Claude `kb_graph service-call-graph`.
- **Understand the *why*.** Read [[ai_knowledge_base/annotations/decisions]] + [[ai_knowledge_base/annotations/gotchas]].
- **See everything in one view.** Open `ai_showcase/index.html` (or its published GitHub Pages URL).
- **Run the next tranche.** `/build-llm-wiki .` from this directory. The POSTMORTEM from the last tranche has already folded into the skill; the next run starts smarter.

---

## What the three output layers are for

| Layer | Audience | When |
|---|---|---|
| `../ai_documentation/` | Humans reading narrative | Onboarding, stakeholder explanations |
| `../ai_knowledge_base/` | AI agents querying structure | Day-to-day dev with Claude Code |
| `papers/` (here) | Humans understanding *why* | Architectural review, risk assessment, migrations |
| `../ai_showcase/` | Everyone | Shareable, browsable, one URL |

Different layers, different cadences — see [[SYNTHESIS]] for how they compose.

---

*Last updated: {{LAST_UPDATED}} · Factory: [repo-mind]({{REPO_MIND_URL}})*
