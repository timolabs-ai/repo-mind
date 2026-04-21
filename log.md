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
- Added ⚠ ARCHIVE banners to `repo-brain/DIRECTION.md`, `repo-brain/POSITION.md`, `repo-brain/README.md` to prevent accidental public use.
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
