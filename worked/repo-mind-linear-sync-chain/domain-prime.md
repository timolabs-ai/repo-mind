---
name: repo-mind-domain-prime
description: One-paragraph domain hint for repo-mind at HEAD=b39cab9. Prepended to every Survey/Draft prompt this tranche.
type: project
scope: engagement
tags: factory, workflow, domain-prime, dogfood
created: 2026-04-21
---

## repo-mind — what this codebase is

`repo-mind` is **two Claude Code skills** (`/onboard-codebase` + `/build-llm-wiki`) that produce reviewer-grade architectural papers on any legacy codebase. The factory metaphor is load-bearing: a **tranche** = one ingest cycle → one paper + tickets + POSTMORTEM. POSTMORTEM deltas fold back into `skills/build-llm-wiki/workflow.md` so the next tranche starts smarter (the "compounding" claim). Output is Karpathy-style: 8-section papers with `file.ext:LINE-LINE` citations, confidence tiers on every Finding (EXTRACTED / INFERRED / AMBIGUOUS). Audience: tech leads and architects inheriting legacy codebases — migration planners, due-diligence consultants, onboarding teams. Cut 2026-04-21: `/cockpit` skill (redundant with surfaces already accessible). Optional Linear integration syncs tickets to a team board; core flow is git-native.

## Domain vocabulary

- **Tranche** — one full 7-step ingest cycle producing one paper
- **Paper** — 8-section Karpathy-style markdown folder at `papers/<slug>/`
- **Cluster** — the architectural motif the paper is about (named `X-chain`, `X-perimeter`, `X-fleet`, `X-wiring`, `X-boundary`)
- **Finding (F1-Fn)** — evidence-backed observation with EXTRACTED / INFERRED / AMBIGUOUS + score
- **Recommendation (R1-Rn)** — action derived from findings
- **POSTMORTEM** — per-tranche reflection that folds back into `workflow.md`
- **Engagement** — the wiki directory for one codebase; its own git repo; lives as sibling to source
- **Cockpit** — *deprecated concept*, skill was cut 2026-04-21
- **Linear sync** — optional push-only mirror from tickets/ to a Linear team; git is truth

## This tranche's cluster — `linear-sync-chain`

Focus: the sync pipeline that pushes git-native tickets/memory/decisions into an external Linear workspace. Three files: `linear_sync.py` (GraphQL client + upsert), `ticket_parsers.py` (stack-agnostic parsers), `orchestrator.py` (the dispatcher that chains parser → sync on every commit via post-commit hook).

Why this cluster: meets the user-aware "I want to review a codebase I know cold" test — every finding can be instantly verified as real-or-bullshit.

## Source
- `README.md` (rewritten this afternoon for audience B — tech lead with legacy codebase)
- `ARCHITECTURE.md` (four-surfaces model, two-git-repos pattern)
- `skills/build-llm-wiki/workflow.md` (7-step cycle)
- `documentation/how-to-use.md` (end-user guide)
