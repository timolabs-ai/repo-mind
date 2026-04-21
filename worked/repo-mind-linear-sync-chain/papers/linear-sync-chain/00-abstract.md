---
paper: linear-sync-chain
section: abstract
order: 0
audience: client
status: draft
last_updated: 2026-04-21
title: "The linear-sync chain — three tiers, one contract, one historical bug"
cluster: linear-sync-chain
authors: [Claude Code (Skill build-llm-wiki)]
paper_type: code-archaeology
---

# Abstract

This paper audits the three-file chain that converts git-native ticket markdown into Linear GraphQL API calls: `tools/linear_sync.py` (769 LOC, 13 GraphQL operations, 4 CLI verbs), `tools/ticket_parsers.py` (326 LOC, pure-function parsers), and `tools/orchestrator.py` (711 LOC, atomic ticket allocation + dispatch). Total scope: 1806 LOC at pinned commit `b39cab9` of `timolabs-ai/repo-mind`.

**Six findings.** F1 — a silent `$teamId: String!` vs `ID!` GraphQL typing bug that bricked every read query, caught by smoke-test rather than review, fixed in commit `9eac87d`. F2 — the parse/dispatch/sync three-tier decomposition is load-bearing because each tier has a different failure contract (blocking, advisory, non-fatal). F3 — upsert-by-title-prefix uses `startsWith([<ID>])` because Linear's Issue type lacks an `externalId` field; the contract is fragile if humans edit titles in Linear's UI. F4 — `fcntl.flock` on `.ticket-lock` makes concurrent `/new` calls from multiple terminals safe; implicit POSIX-only dependency not documented. F5 — backend substitution (Jira, Notion, etc.) is a 14-name import contract owned by `ticket_parsers.py`; the contract is clean but accidentally so, one refactor from breaking. F6 — `clip(s, limit)` parameterized, enabling different description-length caps per backend (Linear 40K vs Airtable 95K) without duplication.

**Three recommendations.** R1 — ship a GraphQL integration-test suite against Linear's introspection endpoint to prevent F1-class regressions (one evening; blocker for third public case study). R2 — document the `LINEAR_STATE_MODE=create|reuse` tradeoff in `GETTING_STARTED.md` (20 min; first real decision a new operator hits has two legitimate answers). R3 — formalize the backend-author contract in `documentation/adding-a-sync-backend.md` (prerequisite for community-contributed stack-packs; Month 2).

**What the reader should leave with**: a clear mental model of the three-tier decomposition, the title-prefix dedup invariant, and the `fcntl.flock` atomicity guarantee. A future backend author (for Jira, Slack, Notion) should be able to add a backend in ~30 minutes of work by following the contract this paper makes explicit.

Every claim cites `file.ext:LINE-LINE` at the pinned SHA. Every finding declares its confidence tier (EXTRACTED / INFERRED / AMBIGUOUS) with a float score in the declared range. `skills/build-llm-wiki/lint/lint-findings.py` passes clean.

Confidence distribution: 4 EXTRACTED (F1, F3, F4, F6) with scores 0.95-1.00; 2 INFERRED (F2, F5) at 0.85. Zero AMBIGUOUS — every uncertainty resolved during Draft. This confidence shape reflects the cluster's nature: most findings are observations of code; the two INFERRED findings climb one level of architectural inference (cross-tier failure-semantics argument, backend-substitution import contract) that another reviewer could reasonably reframe.
