---
paper: linear-sync-chain
section: introduction
order: 1
audience: client
status: draft
last_updated: 2026-04-21
---

# 1. Introduction

## The claim

`repo-mind` produces git-native architectural papers, and an optional Linear mirror lets a team work findings as real issues. Between those two layers sits **a 1806-LOC, three-file chain** that converts markdown into GraphQL API calls — carefully enough that the chain survives re-runs, multi-terminal contention, partial failure, and backend substitution.

This paper audits that chain. Every finding names a design decision or a historical defect with `file:LINE-LINE` evidence; every recommendation is actionable at the repo's HEAD.

## Scope

In scope:

- `tools/linear_sync.py` — the GraphQL client + the 4 CLI verbs (`init`, `push`, `verify`, `status`).
- `tools/ticket_parsers.py` — the backend-agnostic parsers that let Linear + Airtable + any future backend share one input contract.
- `tools/orchestrator.py` — the dispatcher that allocates ticket IDs atomically and chains to whichever sync backend is configured.
- The two git hooks that trigger the chain (`pre-commit`, `post-commit`) — not their own file, but part of the picture.

Out of scope:

- The Airtable backend (`airtable_sync.py`). Referenced as comparison/fallback; not audited.
- The `_upsert_issue` primitive's dedup contract on pathological cases (title collisions across engagements, title mutations by a Linear user). Real-world robustness is discussed in §6, measured in a future tranche.
- The engagement-template's broader scaffolding (templates, `.mcp.json` generation, etc.). Future cluster.

## Why this cluster now

Two reasons:

1. **It's where the real defect lived.** Commit `9eac87d` fixed a GraphQL variable typing bug (`$teamId: String!` should have been `$teamId: ID!`) that bricked every read query. The bug was caught during a smoke-test, not in review. An audit that names the class of mistake — and proposes guardrails — pays forward.

2. **It's the fork between "tool" and "methodology."** The Linear sync is the first non-Claude external surface repo-mind pushes to. If it's sound, repo-mind compose with a team's existing workflow (cheap to adopt). If it's brittle, every adoption fails at Step 2 of `GETTING_STARTED.md`.

## What the reader should leave with

Six findings, three recommendations, a clear understanding of:

- **The three-tier decomposition** (parse / dispatch / sync) — why it's this shape, not flatter.
- **The upsert-by-title-prefix contract** — why dedup uses `startsWith(<id-bracket>)` and what breaks if that invariant breaks.
- **Multi-terminal atomicity** — the one `fcntl.flock` that makes concurrent `/new` calls safe.
- **Backend substitution** — how `ticket_parsers.py` enables swapping Linear for Airtable (or future backends) without rewriting parse logic.
- **The state-strategy toggle** — two legitimate defaults, documented compromises, one lossy collapse called out in code.

A reader who finishes the paper should be able to add a Jira backend in ~30 min by following the contract this paper makes explicit. That's the test.

## Structure

- §2 **Background** — the pre-Linear world (Airtable-only), what Linear adds, the concerns that forced the three-tier shape, and the rationale comments preserved in code.
- §3 **Methodology** — how this paper was produced; reproducibility recipe.
- §4 **Data** — LOC, GraphQL operation count, severity mappings, label schema, git-history evidence for F1.
- §5 **Findings** — F1 through F6, each with confidence tier + score + citations.
- §6 **Discussion** — tradeoffs, alternatives rejected, cross-layer tensions.
- §7 **Recommendations** — R1 through R3, prioritized.
- §8 **References** — every `file:LINE-LINE` cited.
