# ROADMAP — repo-mind

Where the product is going. Written 2026-04-21. Reviewed quarterly.

---

## The bet

`repo-mind` is an **engagement system** that turns any codebase into a team's AI infrastructure in 3 days: structured docs + agent-consumable KB + polished human-facing SPA, plus compounding workflow artifacts (POSTMORTEMs, tickets, memories).

Bet on the AI wave direction: skills as distribution, agents doing the work, compounding over snapshots, delivered artifacts over installed tools, prompts as IP.

Validated on reference engagements (proprietary, non-public). Public proof comes from OSS case studies on household-name codebases (Keycloak, Langflow, Superset, Ghost, Excalidraw, Gitea, ngx-admin, AppFlowy) — one per week, every `file:LINE-LINE` citation reproducible at a pinned commit.

---

## 3-month horizon (2026-04 → 2026-07)

**Goal: useful public product with 8+ real engagements and first monetization signal.**

### Month 1 (April → May)
- Ship `repo-mind` public on GitHub
- Absorb repo-brain's useful modules (MCP server, validator, exporter) into `skills/build-llm-wiki/tools/`
- Publish a Keycloak-derived `ai_showcase/` as live GitHub Pages demo (`timolabs-ai.github.io/keycloak-showcase`)
- Build 3 stack-packs: FastAPI, Flask, Express (all backend-like-Spring, easy ports)
- Run factory on 3 real team repos from existing 10+ engineer network
- One public write-up per engagement

### Month 2 (May → June)
- 3 more stack-packs: Go, React, Angular
- 3 more engagements
- Launch weekly newsletter or blog: "What the factory found this week" — one engagement story per week
- First inbound: someone asks "can you do this for my repo?"

### Month 3 (June → July)
- Flutter stack-pack (the hard one — mobile, widgets, different registry shape)
- 8 engagements total shipped
- **Money signal decision point:** services ($5-15k engagements), open-core (free factory + paid hosted showcase), or neither (stay OSS, build audience)
- Public benchmark: measure compounding claim (T1 vs T5 time + quality) on at least 3 different stacks

**Success = 8 stack-packs + 8 engagements + first paying or high-intent inbound.**

---

## 6-month horizon (2026-04 → 2026-10)

**Goal: category leadership on "engagement system for codebase AI infrastructure."**

- 15-20 engagements across 8+ stacks
- Community plugins: 3rd-party contributors shipping stack-packs (Rails, Phoenix, Laravel, Svelte)
- `ai_showcase/` becomes a standalone viewer — anyone can run `lwf showcase` and get a polished SPA from their wiki
- Linear integration is the default team ticket board; Airtable remains as a legacy alternative
- Self-serve mode: a non-expert can run all 3 skills end-to-end without touching code
- First hosted tier if signal warrants: cloud-hosted showcase viewer + team dashboards at $X/month

**Success = community > self. Someone else runs an engagement without you in the room.**

---

## 12-month horizon (2026-04 → 2027-04)

**Goal: durable either as OSS standard or as profitable services business.**

Two possible shapes, depending on signal:

### Shape A — OSS standard + hosted tier
- 100+ installs of `repo-mind`
- 50+ community-contributed stack-packs
- Hosted showcase tier = revenue
- Factory is to codebase AI what Supabase is to databases: OSS core, paid convenience
- Focus on making the factory self-serve and extensible

### Shape B — Productized consulting
- 30-50 engagements delivered directly
- $500k+ ARR via services
- Factory stays proprietary (or partially OSS for marketing)
- Focus on delivery quality and repeat customers

The fork decides in month 3-6 based on:
- Do users fork and self-serve? → Shape A
- Do users refer new customers? → Shape B

Either is success. Premature commitment to one kills the other.

---

## 24-month horizon (2026-04 → 2028-04)

Frontier models will reshape this category at least twice between now and then. The things that survive the reshape:

1. **Workflow IP** — the 7-step tranche cycle, the 3-day engagement checkpoint
2. **Template quality** — the Karpathy 8-section paper, the 25-file ai_documentation scaffold, the 7-view ai_showcase SPA
3. **Audience + brand** — people who associate your name with "codebase → AI infrastructure"
4. **Community plugins** — stack-packs contributed by others
5. **Case studies** — 30+ public OSS engagements (Keycloak, Langflow, Superset, Ghost, Excalidraw, Gitea, ngx-admin, AppFlowy to start) with measurable outcomes

Things that **don't** survive:
- Specific prompt wording (models change)
- Specific parser implementations (commoditized)
- Specific competitor comparisons (they'll change)
- The name "repo-brain" (already deprecated)

Build for what survives. Stop investing in what doesn't.

---

## Non-goals (explicitly NOT doing)

- Not building a custom LLM (use frontier models)
- Not competing with Graphify on "static LLM-wiki" framing (different shape)
- Not competing with deepagents on "agent harness" (we're a consumer, not a peer)
- Not competing with Cursor/Claude Code/Codex on editor integration (we feed them, not replace them)
- Not supporting every framework (let the community do the long tail)
- Not chasing enterprise sales before month 6 (premature)

---

## Milestones that matter

| When | Signal |
|---|---|
| Month 1 | First non-Timolabs person runs the factory end-to-end |
| Month 2 | First unsolicited GitHub issue from a stranger |
| Month 3 | First paying or high-intent inbound |
| Month 6 | First community-contributed stack-pack |
| Month 9 | First referral ("X sent me") |
| Month 12 | OSS vs services decision locked |
| Month 18 | Path-A: hosted tier launched / Path-B: $500k ARR run-rate |
| Month 24 | Survived at least one model-capability jump without becoming obsolete |
