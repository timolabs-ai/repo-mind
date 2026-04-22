# repo-mind

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skills-5c6ac4)](https://claude.ai/code)
[![Last Commit](https://img.shields.io/github/last-commit/timolabs-ai/repo-mind)](https://github.com/timolabs-ai/repo-mind/commits/main)

**Stop your AI from hallucinating on your codebase.**

Claude and Cursor guess at your code. They invent function names, cite files that don't exist, and miss the three-year-old service that actually answers the question. `repo-mind` gives them a real map of your repo — auto-generated, refreshed on every commit, queried via MCP.

```bash
cd your-repo && claude
/onboard-codebase .
```

That's it. Now ask Claude anything about your code — it reads your repo through a Repomix-backed map, not a guess, and cites `file:LINE-LINE` for every claim.

→ **[See it run on a real repo](./worked/repo-mind-linear-sync-chain/)** — `repo-mind` pointed at its own source. 7,038-word audit paper, 6 findings with confidence tiers, every citation verifiable at SHA `b39cab9`, 12 minutes wall-clock. Start here to judge whether the output is real or LLM-padded.

---

## Who this is for

Developers using Claude Code or Cursor daily who are tired of their AI guessing at the codebase. One install, the KB regenerates on every PR, Claude consults it before grepping.

<details>
<summary>Also useful for PMs, tech leads, migration planners, and auditors →</summary>

- **PMs / new hires / stakeholders** — readable docs anchored to the code, auto-generated, humans edit on top with AI help.
- **Tech leads / architects** inheriting a codebase with >3 years of accumulated complexity.
- **Engineers planning a migration** (Java 8 → 21, Spring 2 → 3, Python 2 → 3, framework X → Y) who need to know what to preserve vs. scrap *before* writing a line of new code.
- **CTOs / auditors / consultants doing due diligence** on an acquired / audited / reviewed codebase — event-driven audit papers on top of the KB.

Less useful for: greenfield projects, codebases you already know cold, single-file scripts, or "give me an answer in 30 seconds" questions (use Claude Code directly).
</details>

---

## Install

```bash
git clone https://github.com/timolabs-ai/repo-mind.git
cd repo-mind && ./install.sh
```

Copies two skills into `~/.claude/skills/`. Open Claude Code anywhere, they're available.

**Requirements:** `python3`, `npx`, `git`, POSIX filesystem (macOS / Linux; Windows via WSL2 only — `fcntl` is used for multi-terminal ticket-allocation safety, see [`worked/repo-mind-linear-sync-chain/`](./worked/repo-mind-linear-sync-chain/) finding F4). Optional: `gh` CLI, a Linear account (free tier works — see [GETTING_STARTED.md](./GETTING_STARTED.md) for setup).

---

## Two skills

**`/onboard-codebase`** — Runs once per codebase. Detects tech stack (multi-signal file markers), writes `.mcp.json` (Repomix always; JavaLens for Java), writes `.repomixignore` (language-specific), bootstraps engagement infra from the template (tools, git hooks, Linear sync), runs a hardcoded-credentials pre-flight grep.

**`/build-llm-wiki`** — Runs once per tranche (5-10 times per codebase). The 7-step cycle:

1. **Survey** — agent explores, proposes a cluster
2. **Check** — verifies the pick is real (type-hierarchy count, structural diff, dependency count)
3. **Confirm** — human gate (pauses; won't proceed without approval)
4. **Draft** — 8-section paper (abstract, intro, background, methodology, data, findings, discussion, recommendations, references)
5. **Interview** — agent asks team questions only humans can answer
6. **Patch** — updates the paper with real answers
7. **Stress-test** — paper must answer the questions it raised

Output per tranche: ~4-12K words across 8 section files, tickets for every finding + recommendation (severity, linked refs), and a POSTMORTEM. POSTMORTEM deltas fold back into the skill's `workflow.md` — **each run starts smarter than the last**.

---

## Linear integration (optional)

Every ticket, decision, and memory file synced from git → Linear by the post-commit hook, in real time. Linear gets:

- **Issues** (`[REPO-001] <title>`) with `type:bug` / `type:finding` / `type:refactor` / `type:observation` / `type:question` / `type:decision` / `type:memory` labels
- **Priority** derived from severity (`critical` → urgent, `high` → 2, `medium` → 3, `low` → 4)
- **Workflow state** from status — configurable: `create` (adds 6 repo-mind states to the team) or `reuse` (maps onto Linear's existing Backlog / Todo / In Progress / Done / Canceled)
- **Project** per engagement, so cross-engagement reporting is a single filter
- **Description** containing every section header (Problem / Evidence / Proposed Solution / Acceptance Criteria / Dependencies) + metadata header + a link back to the source markdown

Direction is **git → Linear only**. Markdown is the source of truth. Linear edits get overwritten on the next commit. Teammates work Linear issues like normal issues; the results come back as commits.

Legacy Airtable backend is still supported (`tools/airtable_sync.py`) for engagements bootstrapped before 2026-04-21.

---

## Runtime helpers (inside `/build-llm-wiki`)

- **`tools/mcp_server/`** — FastMCP stdio server with 11 query tools (`kb_search`, `kb_find_endpoint`, `kb_find_model`, ...) so Claude Code can ask the KB structured questions instead of grepping raw files.
- **`tools/validator/`** — 6-check lint (structural, freshness, drift, refs, content, index) + feedback loop + health dashboard.
- **`tools/exporter/`** — multi-format AI-context renderer: emits `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/repo-mind.mdc`, `.github/copilot-instructions.md` so whichever assistant your team uses consults the KB first.
- **`lint/lint-findings.py`** — advisory checks on every Findings section (W1 missing citation, W2 feature-bullet shape, W3 too-short statement, W4 no analytical term, W5 missing confidence tier + score-range check).

---

## Trust model — every Finding declares its confidence

Every Finding in every paper carries an explicit confidence tier + float score, so a reader knows how much to trust it:

- **`EXTRACTED`** (score 0.95–1.00) — literal, reproducible observation. Anyone can re-run the cited grep or open `file:LINE` and see the finding themselves. No interpretation between code and claim.
- **`INFERRED`** (score 0.60–0.90) — cross-reference across 2+ sources *or* code-structure-to-design-intent inference. Reasonable, but another reviewer could reframe. Lower end when the inference chain is long.
- **`AMBIGUOUS`** (score 0.10–0.30) — flagged for Interview or deferred to Discussion. Any AMBIGUOUS finding must either become EXTRACTED/INFERRED after Patch or move out of Findings.

The `lint-findings.py` W5 check fires if a Finding lacks a tier or the score is outside the tier's range. See [`worked/keycloak-spi/survey.md`](./worked/keycloak-spi/survey.md) for F1-F5 labeled with tiers.

---

## Always-on KB mode (optional but recommended)

`/onboard-codebase` offers to install a Claude Code `PreToolUse` hook that fires before every `Glob` / `Grep` call. The hook emits a one-line stderr reminder:

```
[repo-mind] Before using Glob/Grep: consult AGENTS.md + papers/ at <wiki> first.
            The KB likely has the answer. Cite file:LINE for claims.
```

This turns the KB from *the agent may read AGENTS.md* into *the agent is nudged toward the KB every time it explores*. The hook is a JSON-aware merge into `~/.claude/settings.json` (preserves your existing hooks), idempotent via a `[repo-mind]` marker, and can be scoped per-engagement instead of global if you prefer.

`tools/exporter/exporter.py` also prepends a "How to use this KB — read this first" preamble to every generated `AGENTS.md`, with explicit instructions to consult the KB before grep, cite `file:LINE-LINE`, prefer MCP tools over raw reads, and how to treat AMBIGUOUS tier findings.

---

## Worked examples

Public OSS runs so anyone can verify every `file:LINE-LINE` citation against the pinned commit:

| Target repo | Stack | Status | Folder |
|---|---|---|---|
| [`keycloak/keycloak`](https://github.com/keycloak/keycloak) | Java · Quarkus · SPI plugin framework | Survey pass done; full tranche next | [`worked/keycloak-spi/`](./worked/keycloak-spi/) |
| [`langflow-ai/langflow`](https://github.com/langflow-ai/langflow) | Python · FastAPI | Planned — Week 2 | — |
| [`apache/superset`](https://github.com/apache/superset) | Python · Flask | Planned — Week 3 | — |
| [`TryGhost/Ghost`](https://github.com/TryGhost/Ghost) | Node · Express | Planned — Week 4 | — |

See [`case-studies/`](./case-studies/) for the long-form write-ups.

---

## What's shipped vs. what's planned

| Piece | State |
|---|---|
| 2 Skills (`/onboard-codebase`, `/build-llm-wiki`) | Working |
| Engagement template | Working |
| Linear integration (push-only, idempotent) | Working (smoke-tested end-to-end) |
| MCP server (11 tools) | Working — absorbed from earlier `repo-brain` R&D |
| 6-check validator | Working — absorbed |
| Multi-format exporter + AGENTS.md KB-first preamble | Working |
| Confidence tiers on Findings + W5 lint | Shipped 2026-04-21 |
| Rationale extraction (WHY/NOTE/HACK grep → Background) | Shipped 2026-04-21 |
| Domain prime substep (README/ARCHITECTURE → Survey hint) | Shipped 2026-04-21 |
| Per-tranche cost report in POSTMORTEM | Shipped 2026-04-21 |
| PreToolUse hook for always-on KB mode | Shipped 2026-04-21 |
| `ai_knowledge_base/` + `ai_showcase/` templates (three-artifact output) | Scaffolded 2026-04-21 — templates shipped, not yet populated by a factory run (the dogfood tranche used `papers/` only) |
| `GUIDED-TOUR.md` + `SYNTHESIS.md` + `KB-MAP.canvas` (human-narrative layer) | Scaffolded — `KB-MAP.canvas` regenerator exercised; GUIDED-TOUR + SYNTHESIS templates still unexercised |
| `presentation/` decks (kb-proof, kb-tour) + paper-naming convention (motifs) | Scaffolded — naming convention in use (paper named `linear-sync-chain`); decks unexercised |
| `rebuild-showcase.sh` — one-command sync across all output layers | Scaffolded — smoke-tested on empty wiki; not yet run on a populated engagement |
| **Full factory tranche on repo-mind itself** ([`worked/repo-mind-linear-sync-chain/`](./worked/repo-mind-linear-sync-chain/)) | **First real factory-on-real-codebase run** — 7,038-word 8-section paper, 6 findings (tiered), 3 recommendations, 9 tickets, measured 12-min wall-clock |
| Keycloak survey ([`worked/keycloak-spi/`](./worked/keycloak-spi/)) | Survey pass only — 5 findings (with confidence tiers) + 3 recs + 12 verified citations |
| Spring stack-pack | In progress — Week 1 |
| FastAPI / Flask / Express stack-packs | Planned — Weeks 2-4 |
| React / Go / Angular / Flutter stack-packs | Planned — Month 2 |
| Self-serve showcase CLI | Planned — Month 4 |
| Hosted tier | Planned — Month 6+ if signal |

### What's new (2026-04-21)

**First factory-on-real-codebase run — [`worked/repo-mind-linear-sync-chain/`](./worked/repo-mind-linear-sync-chain/)** (commit [`3d7497f`](https://github.com/timolabs-ai/repo-mind/commit/3d7497f)). The factory was pointed at its own source (`tools/linear_sync.py` + `ticket_parsers.py` + `orchestrator.py`, 1806 LOC) and produced a complete 8-section paper + 9 tickets + measured POSTMORTEM. 12-min wall-clock. Every finding verifiable. Start here to judge whether the factory produces real or LLM-padded output.

**Factory upgrades shipped today (chronological):**

1. **Linear integration as default ticket backend** ([`4a6be8b`](https://github.com/timolabs-ai/repo-mind/commit/4a6be8b)) — replaces Airtable; push-only, idempotent, title-prefix dedup.
2. **Five Graphify-inspired skill upgrades** ([`160ba0f`](https://github.com/timolabs-ai/repo-mind/commit/160ba0f)) — confidence tiers on Findings (EXTRACTED / INFERRED / AMBIGUOUS + W5 lint), rationale-grep substep, domain-prime before Survey, per-tranche cost block in POSTMORTEM, PreToolUse hook for always-on KB mode.
3. **Three-artifact output templates** ([`29abb27`](https://github.com/timolabs-ai/repo-mind/commit/29abb27)) — `ai_documentation/`, `ai_knowledge_base/` (7 subdirs + 8 scripts + MCP server), `ai_showcase/` (7 HTML templates + vis.js explorer).
4. **Human-narrative layer** ([`a048343`](https://github.com/timolabs-ai/repo-mind/commit/a048343)) — `GUIDED-TOUR.md` + `SYNTHESIS.md` + `KB-MAP.canvas` + `presentation/` decks + `rebuild-showcase.sh`. Paper-naming convention (architectural motifs: X-chain / X-perimeter / X-fleet / X-wiring / X-boundary).
5. **Pre-launch cuts** ([`b39cab9`](https://github.com/timolabs-ai/repo-mind/commit/b39cab9)) — killed the dashboard-style skill (redundant with existing surfaces), dropped the jargon phrase for plain "Linear integration," retargeted README for audience B (tech leads / architects with legacy codebases).

**Honest caveat:** most of the above is **scaffolding** (templates, hooks, schemas) that has not yet been exercised on a stranger's codebase. The dogfood run at the top of this list is the first evidence that scaffolding + skill + codebase compose into a real paper. Second external tranche (e.g. on a well-known OSS Python or Java repo) is the next milestone before public posts on Reddit / HN.

---

## The four surfaces

- **Git** (machine truth) — every ticket, decision, memory, paper update is a commit; ticket IDs allocated from git history; nothing disputed
- **Linear** (team ticket board, optional) — GraphQL-backed board auto-populated from git; workflow states + labels + priorities; teammates work issues in Linear, but Linear edits get overwritten on next commit (git wins)
- **File system** (editor) — wiki lives as markdown (Obsidian, VSCode, any editor); wikilinks work across papers
- **MkDocs** (optional publish) — turns the wiki into a searchable static site

Git owns truth. Linear owns view. Editor edits. MkDocs publishes.

---

## Privacy

- **Source code + docs go to Claude's API via your Claude Code session** during the Survey, Draft, and Stress-test substeps. This is how `/build-llm-wiki` produces papers.
- **Tickets, memory, papers, POSTMORTEMs stay in your git repository.** They are yours to commit where you like.
- **Credentials (`linear.env`, `airtable.env`) never leave your machine.** They're git-ignored with a double-guard (`.gitignore` + pre-commit credential grep). The sync scripts only read them to authenticate.
- **No telemetry, no analytics, no third-party calls** from `repo-mind` itself. The only network calls are to Claude (during a factory run) and to Linear (during a ticket sync, if you enable it).
- **The engagement template is self-contained** — you can run it fully offline if you drop the Linear/Airtable sync.

---

## Docs · Knowledge base · Architecture · Roadmap

- [**documentation/how-to-use.md**](./documentation/how-to-use.md) — end-to-end user guide (install, first tranche, Linear, re-running, troubleshooting)
- [**knowledgebase/**](./knowledgebase/) — curated patterns, recipes, FAQ, glossary, architectural decisions
- [ARCHITECTURE.md](./ARCHITECTURE.md) — pipeline, ticket lifecycle, memory lifecycle, compounding claim
- [GETTING_STARTED.md](./GETTING_STARTED.md) — 10-minute cold-start walkthrough
- [ROADMAP.md](./ROADMAP.md) — 3 / 6 / 12 / 24-month horizons
- [PLAN.md](./PLAN.md) — current month's active plan

---

## License

MIT for the skills, engagement template, and runtime helpers (`tools/`). Case studies on third-party OSS codebases include attribution per the target repo's license.

See [LICENSE](./LICENSE).

---

## Questions, feedback, contributions

Open an issue: https://github.com/timolabs-ai/repo-mind/issues

This is early — feedback on what works and what doesn't is genuinely useful. If you run the factory on your own codebase and something breaks, that's the most valuable kind of bug report.
