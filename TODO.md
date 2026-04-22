# TODO — repo-mind

Actionable items. Updated daily. Sorted by week within Month 1.

See PLAN.md for weekly theme. See ROADMAP.md for horizon.

> **2026-04-21 update:** `internal/strategy-v2.md` is now the canonical strategy and supersedes the earlier "Keycloak hero showcase" priority below. The next move per v2 is the **Rung 1 reframe** (1-2 hrs, zero new code) in `skills/onboard-codebase/SKILL.md` §9 + engagement-template CLAUDE.md + a new `memory/domain-prime.md.template`. Priority 3 (Keycloak) is not cancelled, but Rung 1 jumps it.

---

## Now — Week 1 (2026-04-21 → 04-27) — ship the factory + Keycloak case

### Priority 1 — make public

- [x] Flip GitHub visibility to public (`gh repo edit timolabs-ai/repo-mind --visibility public`) — done 2026-04-21
- [x] Add GitHub topics: `claude-code`, `codebase-intelligence`, `llm-wiki`, `engagement-system`, `karpathy`, `knowledge-base` — done 2026-04-21
- [ ] Verify README renders cleanly on github.com

### Priority 2 — absorb repo-brain (already done 2026-04-21)

- [x] `repo_brain/mcp_server/*` → `skills/build-llm-wiki/tools/mcp_server/`
- [x] `repo_brain/core/validator.py`, `feedback.py`, `health.py` → `skills/build-llm-wiki/tools/validator/`
- [x] `repo_brain/core/exporter.py` → `skills/build-llm-wiki/tools/exporter/`
- [x] `repo-brain/README.md` → redirect stub
- [x] Grep proprietary project names across public directories; remove anything found (done 2026-04-21 — only `log.md` and this TODO line retain the terms, both intentionally self-referential)

### Priority 2b — swap ticket backend from Airtable to Linear (done 2026-04-21)

- [x] Extract shared parsers into `tools/ticket_parsers.py` (no-op refactor of `airtable_sync.py`)
- [x] Implement `tools/linear_sync.py` (GraphQL, stdlib-only; init/push/verify/status verbs)
- [x] Add `tools/linear.env.example`; gitignore `tools/linear.env`
- [x] Update `.githooks/pre-commit` to call `ticket_parsers.py validate`
- [x] Update `.githooks/post-commit` to push to Linear (fallback to Airtable for legacy engagements)
- [x] Update `airtable_sync.py` + `airtable.env.example` with deprecation notes
- [x] Update docs: `README.md`, `ARCHITECTURE.md`, `GETTING_STARTED.md`, `CLAUDE.md`, `onboard-codebase/SKILL.md`
- [ ] Smoke-test end-to-end: `init` + `push` + `verify` against a real Linear workspace (blocked on API key)

### Priority 3 — Keycloak case + hero showcase

- [ ] Clone `keycloak/keycloak`, pin a stable recent commit SHA
- [ ] Pick tranche cluster (candidate: OIDC/OAuth adapter subsystem, or token-validation pipeline, or the SPI plugin system)
- [ ] Run `/onboard-codebase .` — produces `.mcp.json` + sibling `KEYCLOAK_WIKI/`
- [ ] Run `/build-llm-wiki KEYCLOAK_WIKI` — 7-step tranche cycle on the chosen cluster
- [ ] Generate the `ai_showcase/` artifact (7 HTML pages + `kb-data.js`) from the Keycloak KB
- [ ] Create a new GitHub repo `timolabs-ai/keycloak-showcase`, push the showcase there
- [ ] Enable GitHub Pages on `timolabs-ai/keycloak-showcase`; verify all 7 pages render at `timolabs-ai.github.io/keycloak-showcase`
- [ ] Write `case-studies/spring-keycloak.md` with the 8 sections, every `file:LINE-LINE` verified against the pinned SHA
- [ ] Update `case-studies/README.md` — move Keycloak from "Queued" to "Published"
- [ ] Update `README.md` status table — mark Spring stack-pack Published / Week 1 shipped

### Priority 4 — launch content

- [ ] Write blog post (600-900 words): *"We built a factory that turns any codebase into a team's AI infrastructure in 3 days. Here's what it found in Keycloak."*
- [ ] Tweet/X thread: 4 tweets (factory exists → 7-step cycle → Keycloak finding → showcase screenshot → call to action)
- [ ] LinkedIn post: longer-form, same content
- [ ] Post to: HN, r/ClaudeAI, r/java (Keycloak angle), r/programming
- [ ] DM 5 engineers you know: "just shipped, would love your eyes"

---

## Week 2 (04-28 → 05-04) — Langflow (FastAPI)

- [ ] Clone `langflow-ai/langflow`, pin SHA
- [ ] Build `skills/onboard-codebase/stack-packs/fastapi/`:
  - [ ] `extraction.md` — prompt for routers, Pydantic models, dependencies
  - [ ] `labels.yml` — FastAPI label map (Routers / Models / Dependencies / Queries)
  - [ ] `patterns/` — 3 sample patterns (router, model, dependency)
  - [ ] `framework-detect.yml` — signals (fastapi in deps, `from fastapi import`)
- [ ] Run `/onboard-codebase` + `/build-llm-wiki` on Langflow (one cluster)
- [ ] Write `case-studies/fastapi-langflow.md`
- [ ] Publish write-up post

---

## Week 3 (05-05 → 05-11) — Superset (Flask)

- [ ] Clone `apache/superset`, pin SHA
- [ ] Build `skills/onboard-codebase/stack-packs/flask/` (mirror FastAPI structure)
- [ ] Run the factory; write `case-studies/flask-superset.md`; publish post

---

## Week 4 (05-12 → 05-21) — Ghost (Express) + consolidate

- [ ] Clone `TryGhost/Ghost`, pin SHA
- [ ] Build `skills/onboard-codebase/stack-packs/express/`
- [ ] Run the factory; write `case-studies/express-ghost.md`; publish post
- [ ] Fold POSTMORTEM deltas from 4 tranche runs into `skills/build-llm-wiki/workflow.md`
- [ ] Update `README.md` with 4 published case study links
- [ ] Write `RETROSPECTIVE-2026-05.md`

---

## Parking lot (Month 2+, not Month 1)

- [ ] React case study: `excalidraw/excalidraw` (Month 2, Week 5)
- [ ] Go case study: `go-gitea/gitea` (Month 2, Week 6)
- [ ] Angular case study: `akveo/ngx-admin` (Month 2, Week 7)
- [ ] Flutter case study: `AppFlowy-IO/AppFlowy` (Month 2, Week 8)
- [ ] Stack-packs: React, Go, Angular, Flutter (Month 2)
- [ ] `lwf showcase` self-serve CLI (Month 4)
- [ ] Benchmark harness for compounding claim (T1 vs T5)
- [ ] Hosted showcase tier design (Month 6+)
- [ ] Community contribution guide for stack-packs
- [ ] Newsletter / blog cadence
- [ ] First paid engagement scoping doc (after inbound)
- [ ] Airtable integration OSS-friendly defaults

---

## Tracking

Daily:
- Write 2-line entry to `log.md` at end of day: what shipped, what blocked, what's tomorrow

Weekly (Friday):
- Check off completed items above
- Move completed Week N items to `log.md` archive
- Update PLAN.md if week went differently than planned

End of month:
- Write retrospective
- Copy unfinished items to Month 2 PLAN.md
- Replace this TODO.md with Month 2's todos

---

## Rules for this file

1. Every item is actionable — starts with a verb, has a clear completion signal
2. No more than 2 weeks out — anything further belongs in PLAN.md or ROADMAP.md parking lot
3. Check off as you go
4. Items sitting uncompleted 2+ weeks get moved to PLAN.md parking or deleted
5. This file is not a scratch pad — stream-of-consciousness goes in `log.md`
