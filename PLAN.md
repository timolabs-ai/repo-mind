# PLAN — Month 1 (2026-04-21 → 2026-05-21)

Current active plan. Replaced at end of month.

See ROADMAP.md for long-horizon. See TODO.md for daily tasks.

---

## Month 1 goal

**Ship repo-mind publicly, publish 4 OSS case studies with verifiable citations on household-name repos (Keycloak / Langflow / Superset / Ghost), publish a Keycloak-derived live showcase demo, launch with 1 write-up per case.**

Success criterion at end of month:
- `github.com/timolabs-ai/repo-mind` is public with >20 stars from organic discovery
- 4 published case studies in `case-studies/` on real OSS repos with `file:LINE-LINE` citations verifiable at pinned commit SHAs
- `timolabs-ai.github.io/keycloak-showcase` is live (the `ai_showcase/` artifact produced by running the factory on Keycloak)
- 4 public write-ups published (one per case study)
- No proprietary-project names anywhere in the public surface
- repo-brain is absorbed; only one product exists externally

---

## Week-by-week

### Week 1 (04-21 → 04-27) — ship the factory + Keycloak case

**Theme:** public launch with a concrete OSS case everyone can verify.

- Monday-Tuesday: README + LICENSE already in place; flip GitHub to public; add topics
- Tuesday-Wednesday: clone `keycloak/keycloak`, pin a commit SHA, run `/onboard-codebase .`, run `/build-llm-wiki .` on one cluster (candidate: Keycloak's adapter subsystem or token validation subsystem)
- Wednesday-Thursday: write `case-studies/spring-keycloak.md`; generate `ai_showcase/` viewer from the Keycloak KB; publish to `timolabs-ai.github.io/keycloak-showcase`
- Thursday-Friday: launch content — 1 blog + 1 tweet + 1 LinkedIn. Link repo-mind + Keycloak case + showcase demo. Three screenshots: 7-step cycle, a Keycloak paper finding, the SPA.

**Week 1 deliverable: repo-mind public + Keycloak case study + live Keycloak showcase + launch post.**

### Week 2 (04-28 → 05-04) — Langflow (FastAPI)

**Theme:** second stack, FastAPI, on a household-name AI-category OSS repo.

- Monday: clone `langflow-ai/langflow`, pin SHA
- Monday-Tuesday: build `stack-packs/fastapi/` (extraction prompt, label map, patterns)
- Tuesday-Wednesday: run `/onboard-codebase .` + `/build-llm-wiki .` on one cluster
- Thursday: write `case-studies/fastapi-langflow.md`
- Friday: write-up post

**Week 2 deliverable: FastAPI stack-pack + Langflow case study + write-up.**

### Week 3 (05-05 → 05-11) — Superset (Flask)

**Theme:** third stack; Flask; very large Apache Foundation codebase.

- Stack-pack + pin + factory run + case study + write-up, same 5-day cadence

**Week 3 deliverable: Flask stack-pack + Superset case study + write-up.**

### Week 4 (05-12 → 05-21) — Ghost (Express) + consolidation

**Theme:** fourth stack; Node/Express; then consolidate.

- Ghost case follows the same cadence
- Days 4-5: consolidate — update factory README with 4 published case study links, fix friction points found in weeks 1-3, fold POSTMORTEMs from tranche runs into `skills/build-llm-wiki/workflow.md`
- End of month: write the month-1 retrospective

**Week 4 deliverable: Express stack-pack + Ghost case study + write-up + month-1 retrospective.**

---

## What NOT to do this month

- Not building React, Angular, Go, Flutter packs — those come in Month 2 (Weeks 5-8)
- Not running team engagements — team-engagements track moves to Month 2+ after public case studies create inbound demand
- Not using any proprietary codebase as public evidence — all public case studies are OSS
- Not trying to monetize — free case studies, build momentum
- Not writing more strategy docs — POSITION.md, DIRECTION.md, ROADMAP.md, PLAN.md, TODO.md are enough
- Not building a landing page — GitHub README + GitHub Pages Keycloak demo is enough for Month 1

---

## Per-case-study template (use every week)

**Day 1 — Prepare**
- Clone target repo, pin commit SHA, add to case-study header
- Check license, attribution requirements
- Skim architecture to pick a tranche cluster

**Day 2 — Run the factory**
- `/onboard-codebase <path>` — factory writes `.mcp.json`, bootstraps engagement infra in sibling wiki dir
- `/build-llm-wiki <wiki-path>` — 7-step tranche cycle on the chosen cluster
- Output: a Karpathy paper (8 section files) + tickets + POSTMORTEM

**Day 3 — Writeup + showcase**
- Write `case-studies/<stack>-<repo>.md` (8 sections)
- (Week 1 only) generate `ai_showcase/` viewer + publish to GitHub Pages
- Verify every `file:LINE-LINE` against the pinned SHA
- Publish write-up post

---

## Key files to create/modify this month

| File | Action |
|---|---|
| `README.md` | Already updated — case studies table, OSS targets only |
| `skills/build-llm-wiki/tools/` | Already absorbed from repo-brain |
| `skills/onboard-codebase/stack-packs/spring/` | Verify — probably already complete; test on Keycloak |
| `skills/onboard-codebase/stack-packs/fastapi/` | NEW — Week 2 |
| `skills/onboard-codebase/stack-packs/flask/` | NEW — Week 3 |
| `skills/onboard-codebase/stack-packs/express/` | NEW — Week 4 |
| `case-studies/spring-keycloak.md` | NEW — Week 1 |
| `case-studies/fastapi-langflow.md` | NEW — Week 2 |
| `case-studies/flask-superset.md` | NEW — Week 3 |
| `case-studies/express-ghost.md` | NEW — Week 4 |
| `timolabs-ai/keycloak-showcase` (separate GitHub Pages repo) | NEW — Week 1 |
| `RETROSPECTIVE-2026-05.md` | NEW — end of month |

---

## Tracking

Weekly check-in (written to `log.md`):
- What shipped
- What blocked
- POSTMORTEM deltas to fold into `skills/build-llm-wiki/workflow.md`
- Inbound signals (stars, issues, DMs, repo traffic)

Monthly retrospective at month-end:
- Did the 4 case studies ship?
- Did the 4 stack-packs (Spring, FastAPI, Flask, Express) ship?
- Was anything missing from the factory template?
- Do Month 2 targets need to adjust?

---

## Dependencies on external stuff

- GitHub public repo + Pages (flip visibility + enable Pages)
- Anthropic API credits (existing)
- OSS target repos (no consent needed — all Apache-2 / MIT / AGPL with fair-use commentary)

---

## If things go wrong

- **Target repo too large to tranche in 3 days** → narrow the cluster further; one subsystem (e.g. Keycloak's OIDC flow, not all of Keycloak)
- **Stack-pack takes more than 2 days to build** → ship the case study without stack-pack automation; hand-extract the registry
- **Launch post gets zero engagement** → keep shipping weekly case studies regardless; momentum is the product
- **Maintainer of an OSS target objects after publication** → pull the case study, substitute a fallback, publish a note

---

## The single most important thing

**Ship repo-mind publicly by end of Week 1, with the Keycloak case + live showcase as proof.** Every day it stays private, adjacent tools gain mindshare. The factory is good enough now. Shipping it with Keycloak is what turns claims into evidence.
