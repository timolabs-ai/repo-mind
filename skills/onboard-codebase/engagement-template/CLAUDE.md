# Engagement Root

> **First action in every new session: run `/cockpit`.** It reads the live state of this engagement — tickets, papers, memories, what's urgent — and guides you to the right next action. The system leads you. Don't skip this.

## What this directory is

This is a **knowledge-base-for-a-codebase** engagement root. It tracks the analysis of a source codebase using structured Karpathy-style papers, evidence-backed tickets, and an auditable git trail.

## Layout

```
.
├── CLAUDE.md        ← you are here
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

## Three Skills

- **`/cockpit`** — front door. Run first. Shows state, proposes next action.
- **`/build-llm-wiki`** — runs the analysis cycle (Survey → Confirm → Draft → Interview → Patch → Stress-test).
- **`/onboard-codebase`** — sets up a new codebase for analysis (you've already done this if this dir exists).

## Protocol

1. Run `/cockpit` → see what's next
2. Follow the cockpit's recommendation (validate a bug, start a tranche, answer an interview question)
3. Every commit auto-pushes to git origin + Linear (via hooks). Linear is the team cockpit; Linear edits get overwritten on the next commit — **markdown is the source of truth**.
4. If stuck, run `tools/signal.sh --block "description"` to flag the observer
5. When done, run `tools/signal.sh --done "milestone"` to mark progress
