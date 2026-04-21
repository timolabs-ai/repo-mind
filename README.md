# repo-mind

**An engagement system that turns any codebase into a team's AI infrastructure in 3 days.**

You point it at any repo (Java, Python, Node, Go, Rust — any stack). It produces three things a team actually adopts on day one:

1. **`ai_documentation/`** — 25+ structured markdown files for humans (architecture, business logic, data flow, deployment, troubleshooting, glossary)
2. **`ai_knowledge_base/`** — agent-consumable KB with registry + graphs + Karpathy-style papers + POSTMORTEMs, every finding cited as `file.ext:LINE-LINE`
3. **`ai_showcase/`** — 7-page polished HTML viewer over the KB (interactive graph, docs-vs-KB comparison, onboarding walkthrough, integration patterns)

Inspired by Andrej Karpathy's insight: *write docs that AI can read so AI can help humans code faster*.

```
[any codebase]
      │
      ▼
┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
│ /onboard-codebase│─▶ │ /build-llm-wiki  │─▶ │    /cockpit      │
│  detect stack    │   │  7-step tranche  │   │  front door UX   │
│  MCP config      │   │  Karpathy papers │   │  live state read │
│  bootstrap infra │   │  compounding     │   │  routes actions  │
└──────────────────┘   └──────────────────┘   └──────────────────┘
      │                        │                        │
      └────────────────────────┴────────────────────────┘
                               ▼
        ai_documentation/ + ai_knowledge_base/ + ai_showcase/
               (what a team adopts on day 1)
```

---

## Why this, why now

The AI wave in April 2026 has converged on a few things: **skills as distribution, agents doing the work, compounding memory over snapshots, delivered artifacts over installed tools**. This project is built on all four.

Most existing tools in this space ship a graph JSON or a Python package and walk away. None ship what a team actually uses day one: human docs, agent KB, and a polished SPA together, with an engagement process that hands it off.

That's the gap this fills.

---

## Three Skills that work together

### `/onboard-codebase`
The factory entry point. Runs once per engagement.

- Detects tech stack via multi-signal file markers
- Writes `.mcp.json` (Repomix + JavaLens for Java)
- Writes `.repomixignore` (language-specific)
- Bootstraps engagement infra (tickets, memory, tools, git hooks, Linear sync)
- Creates sibling `<CODEBASE>_WIKI/` if source must stay read-only
- Stack-pack plugins handle per-framework extraction (Spring, FastAPI, Flask, Express, Go, React, Angular, Flutter — rolling out Q2 2026)

### `/build-llm-wiki`
The Karpathy paper scaffolder. Runs once per tranche (5-10 times per codebase).

The 7-step per-tranche cycle:

1. **Survey** — agent explores, proposes a cluster
2. **Check** — verifies pick is real (type-hierarchy count, structural diff, dependency count)
3. **Confirm** — human gate
4. **Draft** — 8-section paper (abstract, intro, background, methodology, data, findings, discussion, recommendations, references)
5. **Interview** — agent asks team questions only humans can answer
6. **Patch** — updates paper with real answers
7. **Stress-test** — paper must answer the questions it raised

Output per tranche: a paper (~4K-12K words across 8 section files), tickets for every finding + recommendation (severity, linked refs), and a POSTMORTEM that feeds back into `workflow.md` — the factory learns.

**Compounding:** tranche time and bulk trend down across runs on the same codebase while analytical density holds. POSTMORTEM deltas feed back into `workflow.md`; the next run starts smarter.

### `/cockpit`
Front door. Runs anytime the operator is unsure what to do next.

- Detects engagement root (walks up for `tools/orchestrator.py` + `tickets/` + `memory/`)
- Reads live state (orchestrator status, git log, pending decisions, critical bugs)
- Radar sweep + one recommended action + alternatives

---

## Install

```bash
git clone https://github.com/timolabs-ai/repo-mind.git
cd repo-mind
./install.sh
```

Copies the 3 skills into `~/.claude/skills/`. Open Claude Code anywhere and they're available.

**Requirements:** `python3`, `npx`, `git`. Optional: `gh` CLI, a Linear account for the team cockpit (free tier works — see [GETTING_STARTED.md](./GETTING_STARTED.md)).

---

## Five-minute tour

```bash
# 1. Onboard any codebase
cd /path/to/your-repo
claude
/onboard-codebase .

# 2. Skill detects stack, writes .mcp.json + .repomixignore, bootstraps engagement
# 3. cd to the wiki dir it created

cd /path/to/YOUR_REPO_WIKI
claude
/build-llm-wiki .

# 4. Skill surveys, proposes a cluster, pauses at the Confirm gate
# 5. You confirm; Skill drafts, interviews, patches, stress-tests
# 6. Two hours later: a paper in papers/, tickets, audit trail in git

# Anytime you're unsure what to do next
/cockpit
```

See [GETTING_STARTED.md](./GETTING_STARTED.md) for the full walkthrough.

---

## Runtime helpers (inside `/build-llm-wiki`)

- **`tools/mcp_server/`** — FastMCP stdio server with 11 query tools (`kb_search`, `kb_find_endpoint`, `kb_find_model`, ...)
- **`tools/validator/`** — 6-check lint (structural, freshness, drift, refs, content, index) + feedback loop + health dashboard
- **`tools/exporter/`** — multi-format AI-context renderer (AGENTS.md / CLAUDE.md / .cursor/rules / copilot-instructions.md)

---

## Case studies

Rolling out Q2 2026 — one per week, each on a household-name OSS codebase so readers can verify every `file:LINE-LINE` citation against real code:

| Stack | Target repo | Status |
|---|---|---|
| Java Spring | [`keycloak/keycloak`](https://github.com/keycloak/keycloak) | 🚧 Week 1 (in flight) |
| Python FastAPI | [`langflow-ai/langflow`](https://github.com/langflow-ai/langflow) | 🗓️ Week 2 |
| Python Flask | [`apache/superset`](https://github.com/apache/superset) | 🗓️ Week 3 |
| Node Express | [`TryGhost/Ghost`](https://github.com/TryGhost/Ghost) | 🗓️ Week 4 |
| React | [`excalidraw/excalidraw`](https://github.com/excalidraw/excalidraw) | 🗓️ Week 5 |
| Go | [`go-gitea/gitea`](https://github.com/go-gitea/gitea) | 🗓️ Week 6 |
| Angular | [`akveo/ngx-admin`](https://github.com/akveo/ngx-admin) | 🗓️ Week 7 |
| Flutter | [`AppFlowy-IO/AppFlowy`](https://github.com/AppFlowy-IO/AppFlowy) | 🗓️ Week 8 |

See [`case-studies/`](./case-studies/) for the index and published writeups.

**Hero demo** (coming end of Week 1): `timolabs-ai.github.io/keycloak-showcase` — the `ai_showcase/` artifact generated by running the factory on Keycloak, published as a browsable SPA with an interactive graph, 7 HTML views, and reproducibility instructions.

---

## The four surfaces

- **Git** (machine truth) — every ticket, decision, memory, paper update is a commit; ticket IDs allocated from git history; nothing disputed
- **Linear** (team cockpit) — GraphQL-backed board auto-populated from git; workflow states + labels + priorities; teammates work issues in Linear, but Linear edits get overwritten on next commit (git wins)
- **File system** (editor) — wiki lives as markdown (Obsidian, VSCode, any editor); wikilinks work across papers
- **MkDocs** (optional publish) — turns the wiki into a searchable static site

Git owns truth. Linear owns view. Editor edits. MkDocs publishes.

*Airtable is retained as a legacy sync backend (`tools/airtable_sync.py`). New engagements default to Linear.*

---

## Architecture

See [ARCHITECTURE.md](./ARCHITECTURE.md) for the full pipeline, ticket lifecycle, memory lifecycle, and compounding claim details.

---

## Roadmap

See [ROADMAP.md](./ROADMAP.md) for 3/6/12/24-month horizons. Current active plan in [PLAN.md](./PLAN.md). Daily checklist in [TODO.md](./TODO.md).

---

## Status (April 2026)

| Piece | State |
|---|---|
| 3 Skills (`/onboard-codebase`, `/build-llm-wiki`, `/cockpit`) | ✅ Working |
| Engagement template | ✅ Working |
| MCP server (11 tools) | ✅ Absorbed from earlier `repo-brain` R&D project |
| 6-check validator | ✅ Absorbed |
| Multi-format exporter | ✅ Absorbed |
| Spring stack-pack | 🚧 Week 1 — Keycloak case study |
| FastAPI / Flask / Express stack-packs | 🗓️ Weeks 2-4 |
| React / Go / Angular / Flutter stack-packs | 🗓️ Month 2 (Weeks 5-8) |
| Self-serve `lwf showcase` CLI | 🗓️ Month 4 |
| Hosted showcase tier | 🗓️ Month 6+ if signal |

---

## License

MIT for the skills, engagement template, and runtime helpers (`tools/`). Case studies on third-party OSS codebases include attribution per the target repo's license.

See [LICENSE](./LICENSE).

---

## Why the name

*Factory* because it compounds: POSTMORTEMs from each tranche fold into `workflow.md`, so the next run starts smarter. *LLM wiki* after Karpathy's 2024 insight that docs should be written for AI, not just humans. What it produces is both — a human-readable team wiki and an agent-consumable memory.
