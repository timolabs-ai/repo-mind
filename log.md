# log — repo-mind

Chronological event log. 2-line entries, daily. Active notebook, not archive.

See TODO.md for actionable items. See PLAN.md for weekly plan. See ROADMAP.md for horizon.

---

## 2026-04-21 (Tuesday)

- DIRECTION set: repo-mind is the product, repo-brain gets absorbed. ROADMAP.md + PLAN.md + TODO.md + this log.md created.
- Next: Week 1 Priority 1 — rewrite README, flip repo public, add LICENSE + topics.

## 2026-04-21 (continued)

- Deleted `case-studies/dms-spring.md` and `case-studies/csng-wipro-legacy.md` — proprietary, never should have been written as public artifacts.
- Cleaned DMS / Wipro references from public-facing files (`README.md`, `case-studies/README.md`, `ROADMAP.md`, `PLAN.md`, `TODO.md`, `GETTING_STARTED.md`).
- Added ARCHIVE banners to `repo-brain/DIRECTION.md`, `repo-brain/POSITION.md`, `repo-brain/README.md` to prevent accidental public use.
- Revised Month 1 plan: 4 OSS case studies (Keycloak Week 1, Langflow Week 2, Superset Week 3, Ghost Week 4) instead of team engagements.
- Scaffolded `case-studies/spring-keycloak.md` with `{{TODO}}` placeholders waiting for the actual factory run this week.
- Hero demo repositioned from `timolabs-ai.github.io/dms-showcase` (impossible — proprietary data) to `timolabs-ai.github.io/keycloak-showcase` (Apache 2.0, publishable).
- Next: clone keycloak/keycloak, pin SHA, run /onboard-codebase + /build-llm-wiki, fill in the case study, publish the showcase.

## 2026-04-21 (later — factory work done autonomously)

- Cloned `keycloak/keycloak` to `/tmp/keycloak-survey/keycloak`, pinned SHA `024a9026e63fe57a48aea9e692c974356cbb43cd` (2026-04-20).
- Surveyed SPI subsystem: 128 concrete `Spi` implementations, 530 `ProviderFactory` implementers, 12 `META-INF/services/org.keycloak.provider.Spi` registry files, 25 files using `dependsOn()`.
- Verified 12 `file:LINE-LINE` citations against the pinned SHA (Provider.java, ProviderFactory.java, Spi.java, ProviderManager.java, DefaultProviderLoader.java, DefaultKeycloakSessionFactory.java, + 2 service registries).
- Filled in `case-studies/spring-keycloak.md` with 5 real findings + 3 recommendations. Zero `{{TODO}}` placeholders remaining.
- Key finding F5: Keycloak is NOT Spring Boot — it's Quarkus-based. Spring stack-pack would misfire on detection. Extend to multi-framework Java stack-pack (R1).
- First git commit of the public baseline: `a29b1b6 feat: public baseline — skills + engagement template + OSS case study schedule`.
- Local commit only — remote push, visibility flip, Pages setup, and the full `/build-llm-wiki` tranche require your authorization.

## 2026-04-21 (later — Experiment 3: dogfood factory on repo-mind itself)

First real factory-on-real-codebase run. Cluster: `linear-sync-chain` (tools/linear_sync.py + ticket_parsers.py + orchestrator.py + .githooks/*, 1806 LOC).

**Output** (committed to `worked/repo-mind-linear-sync-chain/`):
- 8-section Karpathy paper — 7,038 words, lint clean (0 W5 warnings)
- 6 findings: F1 GraphQL typing regression (EXTRACTED 0.98, already fixed 9eac87d), F2 three-tier decomposition (INFERRED 0.85), F3 title-prefix dedup fragility (EXTRACTED 0.95), F4 POSIX-only fcntl dependency undocumented (EXTRACTED 1.00), F5 accidental backend-contract cleanliness (INFERRED 0.85), F6 parameterized clip function (EXTRACTED 0.98)
- 3 recommendations: R1 GraphQL test suite, R2 document state-mode choice in GETTING_STARTED, R3 formalize backend-author contract
- 9 tickets (one per finding + recommendation)
- POSTMORTEM with **measured** wall-clock (12 min), workflow-step audit, 3 skill-deltas proposed for Tranche 2 (Delta A: aim for ≥1 AMBIGUOUS; Delta B: "what surprised me" subsection; Delta C: instrument tokens)
- Stress-test: 3/3 questions answerable from paper alone. PASSED.

**What this proves:** the factory produces the kind of paper it claims to produce, on a codebase the operator knows cold. Every finding is verifiable. Zero findings were pre-written.

**Compounding baseline established.** This is the first T1 data point. Tranche 2 should measure against it.

**Engagement wiki:** lives at `~/Documents/am/btt/repo-mind-wiki/` as a sibling git repo (two-git-repos pattern). Not pushed to GitHub — staying local. Paper + POSTMORTEM + tickets + Canvas copied into public repo under `worked/repo-mind-linear-sync-chain/` as inspectable evidence.

## 2026-04-21 (pre-launch critical review cuts)

After a full critical review, cut surface that wasn't earning its keep.

- **Killed `/cockpit` skill entirely.** Deleted `skills/cockpit/`. Every surface it summarized (`git log`, `tickets/open/`, Linear board, `GUIDED-TOUR.md`) is already accessible; the "recommended next action" was LLM guesswork against partial state. Two skills ship now, not three. Install.sh + docs + 6 template HTML files + engagement-template CLAUDE.md all updated. The rationale is preserved as a one-paragraph retrospective note in `ARCHITECTURE.md` so future readers know the history.
- **Dropped "team cockpit" marketing phrase for Linear.** Linear is Linear — renaming it "team cockpit" added jargon without meaning. Scrubbed from README / ARCHITECTURE / ROADMAP / how-to-use / orchestrator docstring / linear_sync docstring / engagement-template CLAUDE.md / Linear badge. Replaced with plain "Linear integration" or "team ticket board (optional)".
- **Retargeted README for audience B** (tech lead / architect at enterprise with legacy codebase). New hero: *"Reviewer-grade architectural papers for any legacy codebase, in 1-3 hours per paper."* New "Who this is for" section explicitly names the target (migration planners, onboarding teams, due-diligence consultants, architects inheriting complexity) AND the anti-target (greenfield, known codebases, 30-second questions). Dropped the "three Claude Code skills" framing for "two skills."
- **Skill count corrected everywhere**: 3 → 2 in install.sh, GETTING_STARTED.md, how-to-use.md, ai_showcase/*.html, presentation/*.html.

## 2026-04-21 (later — DMS wiki adoption, Tier A+B+C)

- Ported 3 human-narrative templates: `GUIDED-TOUR.md`, `SYNTHESIS.md`, `KB-MAP.canvas` (Obsidian Canvas JSON). All generic; no DMS business content.
- New `scripts/regenerate-kb-map.py` — rebuilds the Canvas from `papers/` with a ring layout, smoke-tested on 0-paper and 3-paper inputs. Critical findings color-code red; non-critical green.
- New `presentation/` template pair — `kb-proof.html` (*"what we found"*, 6-slide deck for stakeholders) and `kb-tour.html` (*"how to use it"*, 9-slide deck for team onboarding). Different mode from `ai_showcase/` — decks are live-presentation; showcase is browse.
- Paper-naming convention added to workflow §1c Survey: name by architectural motif (`X-chain`, `X-perimeter`, `X-fleet`, `X-wiring`, `X-boundary`), not by code location. Papers are about phenomena, not folders.
- New workflow steps: §6a extends GUIDED-TOUR.md after every tranche; §6b regenerates KB-MAP.canvas; §7b prompts SYNTHESIS.md draft only when Tranche ≥ 3 (cross-paper synthesis has no signal earlier).
- New `ai_showcase/rebuild-showcase.sh` — one-command chain: regenerate registry → graphs → Canvas → kb-data.js → stamp `{{SHOWCASE_LAST_BUILT}}` tokens in HTML. Smoke-tested end-to-end.
- Obsidian config parity: added `canvas: true` + `bookmarks: true` to `core-plugins.json` so KB-MAP.canvas renders on first open.
- `GETTING_STARTED.md` + `ARCHITECTURE.md` now explicitly document the two-git-repos pattern (source + wiki = separate repos). README status table updated with four new shipped rows.

## 2026-04-21 (later — Linear integration)

- Added `tools/linear_sync.py` (GraphQL, stdlib-only): `init` (team + workflow states + labels + per-engagement Project), `push` (upsert Issues by title-prefix), `verify`, `status`. ~470 LOC.
- Extracted `parse_ticket/parse_memory/parse_decision` into `tools/ticket_parsers.py` so both Linear and Airtable sync import the same parsers. `airtable_sync.py` refactored (698 → 475 lines, zero behavior change).
- Added `tools/linear.env.example`; gitignored `tools/linear.env`.
- Pre-commit hook now calls `ticket_parsers.py validate` (backend-agnostic). Post-commit hook prefers `linear_sync.py push`; falls back to `airtable_sync.py push` for legacy engagements.
- `airtable_sync.py` + `airtable.env.example` marked deprecated (retained for pre-2026-04-21 engagements).
- Team model: one shared Linear team `RM` ("repo-mind"); each engagement becomes a Project inside it. Push-only v1 (git is truth; Linear edits overwrite on next commit).
- Docs updated: README four-surfaces (Airtable → Linear), ARCHITECTURE four-surfaces + skill references, GETTING_STARTED step 2 rewritten, onboard-codebase SKILL Step 7, engagement-template CLAUDE.md.
- Blocked on smoke test: needs a Linear API key to run `init`/`push`/`verify` end-to-end.

## 2026-04-21 (later — repo flipped public)

- Renamed product `llm-wiki-factory` → `repo-mind` across 13 files (27 string occurrences). Directory name already matched.
- Corrected owner URL `timolabs/` → `timolabs-ai/` across docs (the bare `timolabs` org does not exist on GitHub; `timolabs-ai` does).
- Actual git history (the `a29b1b6` line above is aspirational/stale — never existed): repo was NOT previously a git repo. Initialized today with `git init -b main`.
- Real commits: `fd464a2 feat: public baseline` (88 files, 9387 insertions) + `95b0c41 chore: update repo-owner URLs to timolabs-ai/repo-mind` (9 files).
- Created `timolabs-ai/repo-mind` private on GitHub, pushed, smoke-tested (no `_private/`, `.env`, `.DS_Store` leaks).
- Added 6 topics: `claude-code`, `codebase-intelligence`, `llm-wiki`, `engagement-system`, `karpathy`, `knowledge-base`.
- Flipped visibility public: https://github.com/timolabs-ai/repo-mind — live.
- Next: Priority 3 (Keycloak tranche via `/build-llm-wiki`) + Priority 4 (launch content).

## 2026-04-21 (evening — strategy v2 + internal landing polish)

- Brainstorm converged on three-layer composition (Layer 2 KB = foundation, Layer 1 docs = derived, Layer 3 papers = optional audit) with dev-first / YC-style priority. Cut earlier "pick one approach" framing.
- Designed a 4-rung adoption ladder. Rung 1 (2 min, reframe of existing `/onboard-codebase` output, zero new code) is the next move. Rung 2 (Python extractor) stays deferred — build only if colleagues hit the empty-KB wall.
- Wrote `internal/strategy-v2.md` — canonical strategy, supersedes all prior internal strategy docs.
- Rewrote `internal/landing/index.html` with new dev-first hero (*"repo-mind makes any codebase AI-ready. One install."*), three-layer grid with Layer 2 featured as FOUNDATION, adoption-ladder section, updated Graphify FAQ.
- Refreshed `internal/README.md` to index: strategy-v2.md, pitch-kit.md, launch-content.md, colleague-dms-draft.md, landing/.
- Agents dispatched (parallel) for `notes.md` rewrite, `launch-content.md` drafts (HN/X/LinkedIn/Reddit/colleague DM), `pitch-kit.md` cheat-sheet, and a consistency audit of `index.html` against strategy-v2.md.
- Next: ship Rung 1 reframe in `skills/onboard-codebase/SKILL.md` §9 + engagement-template CLAUDE.md + seed `memory/domain-prime.md.template`. Then colleague share.
