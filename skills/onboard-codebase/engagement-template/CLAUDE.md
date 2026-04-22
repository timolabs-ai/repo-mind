# Engagement root

> **First file to open in every new session: `GUIDED-TOUR.md`** — it's the top-level walkthrough showing what this engagement has produced, which papers exist, and what's open. If this is your first time in this directory, read that first.

## What this directory is

This is a **repo-mind engagement root** — the output of running the `/build-llm-wiki` skill against a source codebase. It contains structured Karpathy-style papers, evidence-backed tickets, and an auditable git trail.

## Layout

```
.
├── CLAUDE.md        ← you are here (agent orientation — for AI agents)
├── GUIDED-TOUR.md   ← human orientation — read first on every session
├── SYNTHESIS.md     ← cross-paper analysis (once Tranche ≥ 3)
├── KB-MAP.canvas    ← Obsidian visual map (auto-regenerated)
├── tools/           ← orchestrator.py, linear_sync.py, ticket_parsers.py, signal.sh
├── tickets/         ← findings, bugs, recommendations (per-codebase prefix)
├── memory/          ← engagement context (loaded by every session)
├── papers/          ← Karpathy-style analysis papers (one per tranche)
├── setting-b/       ← orientation material (pointers to business docs, never cited)
├── .githooks/       ← pre-commit validation + post-commit Linear sync + auto-push
├── .mcp.json        ← MCP servers (Repomix + language-specific tools)
├── .repomixignore   ← what to exclude from code packs
└── JOURNAL.md       ← append-only event log (communication channel)
```

## The two skills this engagement was built with

- **`/onboard-codebase`** — set up a new codebase for analysis (already done if this directory exists).
- **`/build-llm-wiki`** — run the analysis cycle (Survey → Confirm → Draft → Interview → Patch → Stress-test). One tranche produces one paper.

## Protocol

1. **Read `GUIDED-TOUR.md`** first — what's been produced, what's still open.
2. **Pick your action**: start a new tranche (`/build-llm-wiki .`), answer a pending decision ticket, validate a critical finding, or patch a paper.
3. **Every commit** auto-pushes to git origin + Linear (if configured) via hooks. Linear edits get overwritten on the next commit — **markdown is the source of truth**.
4. **If stuck**: `tools/signal.sh --block "description"` to flag an observer watching via git fetch.
5. **When done**: `tools/signal.sh --done "milestone"` to mark progress.

## Try right now (first-session prompt)

If this engagement was just created by `/onboard-codebase` and no paper exists yet, the quickest way to see value is to ask Claude a grounded question against the source directly:

> *Walk me through `<entry-point-path>` in the source repo. Cite `file:LINE` for every claim. Consult the Repomix MCP before you grep.*

`memory/domain-prime.md` (seeded at onboarding, enriched during `/build-llm-wiki`) holds the working hypothesis about what this codebase does — load it for Survey context.

Full factory output (tiered findings, tickets, POSTMORTEM) comes from `/build-llm-wiki .` once you're ready for the 90-minute tranche.
