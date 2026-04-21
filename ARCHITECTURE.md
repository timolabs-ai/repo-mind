# Architecture

How the pipeline actually works. Read after `GETTING_STARTED.md` if you want to understand why each piece is shaped the way it is.

## The four surfaces

Any engagement touches four surfaces:

- **Git** (machine truth) — every ticket, decision, memory, and paper update is a commit. Ticket IDs are allocated from git history. Nothing can be lost or disputed.
- **Airtable** (human cockpit) — visual dashboard auto-populated from git. Filter by severity, type, status. Not authoritative — if Airtable and git disagree, git wins.
- **File system** (editing) — the wiki lives as markdown files in a directory tree. Edit in any editor (Obsidian, VSCode, etc.). Wiki links work across papers.
- **MkDocs** (optional publish) — turns the wiki into a searchable static site for client delivery.

Git owns the truth. Airtable owns the view. Editor edits. MkDocs publishes.

## The three Skills

### `/onboard-codebase`

The factory entry point. Runs once per codebase.

**Steps:**
1. Resolve path + derive codebase name
2. Detect tech stack via multi-signal file markers
3. Detect language runtime (Java version, Python version — only if needed for MCP config)
4. Write `.mcp.json` — always Repomix; JavaLens added only for Java
5. Write `.repomixignore` — language-specific template (maven/gradle/node/python/go/rust/universal) plus codebase-specific additions
6. Create the sibling wiki directory (naming convention: `<CODEBASE_UPPER>_WIKI/` if source must stay read-only)
7. Bootstrap engagement infra from `engagement-template/` when none exists (tools, hooks, templates, .gitignore)
8. Run security pre-flight grep
9. Print pre-flight checklist

The Skill never touches the source codebase. `.mcp.json` and `.repomixignore` go at the wiki root (or at the codebase root if source is writable and the user prefers it).

### `/build-llm-wiki`

The Karpathy paper scaffolder. Runs once per tranche (5-10 times per codebase).

**The 7-step per-tranche cycle:**
1. **Survey** — AI explores the codebase looking for the most architecturally significant cluster. Uses Repomix packs + JavaLens (if Java) + grep.
2. **Check 2** — AI verifies its pick is real, not a mirage. Three validated variants: type-hierarchy count, structural diff, dependency count.
3. **Confirm gate** — Skill pauses. Human reviews and approves the cluster + outline.
4. **Draft** — AI writes the 8-section paper: abstract, intro, background, methodology, data, findings, discussion, recommendations, references. Every finding cites `file.ext:LINE-LINE`.
5. **Interview** — AI asks questions that only the team can answer (severity gates, historical context, usage frequency).
6. **Patch** — Updates the paper based on real answers.
7. **Stress-test** — Verifies the paper can answer the questions it raised.

Output:
- One paper (~4K-12K words across 8 section files)
- Tickets for every finding and recommendation (with severity, source, linked refs)
- A POSTMORTEM reflecting on what worked + what didn't

POSTMORTEMs feed back into the Skill's `workflow.md` — the factory learns.

### `/cockpit`

The front door. Runs anytime the user is unsure what to do next.

**Behavior:**
1. Detects engagement root from cwd (walks up looking for `tools/orchestrator.py` + `tickets/` + `memory/`)
2. Reads live state (orchestrator status, git log, pending decisions, critical bugs)
3. Leads with the value proposition (what the system does for the user)
4. Gives a 4-bullet radar sweep (KB size, what's tracked, what's urgent, what's pending)
5. Proposes one recommended action + 2-3 alternatives
6. Walks the user through their chosen path step by step

The cockpit doesn't write anything. It routes.

## The engagement template

When `/onboard-codebase` bootstraps a new engagement, it copies `skills/onboard-codebase/engagement-template/` to the target location. The template contains:

- `tools/orchestrator.py` — ticket allocation, triage, sync orchestration. Uses `fcntl.flock` for multi-terminal safety. Path-parameterized via `__file__` — works from any location.
- `tools/airtable_sync.py` — push-only markdown → Airtable mirror. Three tables: Tickets, Decisions, Memory.
- `tools/airtable.env.example` — placeholder credentials; rename to `airtable.env` after filling in.
- `.githooks/pre-commit` — validates parsers + scans for staged credentials.
- `.githooks/post-commit` — auto-pushes to Airtable when tickets/ or memory/ change.
- `tickets/{open,triage,resolved,decisions}/` — four lifecycle buckets.
- `tickets/TEMPLATE.md` — the standard ticket format.
- `memory/TEMPLATE.md` — the standard memory format.
- `.gitignore` — blocks `tools/airtable.env` at the top (double-guard).

## The ticket lifecycle

```
                [observation found during Survey or Draft]
                           │
                           ▼
                    tickets/triage/
                           │
               triage (4-surface sweep: git / terminals / KB / tickets)
                           │
                           ▼
                    tickets/open/
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
  fix / validate / answer        no further action
              │                         │
              ▼                         ▼
      tickets/resolved/          tickets/resolved/
```

IDs are allocated from `max(git_log_ids ∪ filesystem_ids) + 1` — safe across concurrent terminals thanks to `flock`.

## The memory lifecycle

Memories are small markdown files with frontmatter (`name`, `description`, `type` ∈ {user, feedback, project, reference}). They describe:

- **user** — the operator's preferences and role
- **feedback** — explicit rules from the operator ("do this, don't do that")
- **project** — facts about this engagement (decisions, scope, deadlines, team)
- **reference** — pointers to external resources (codebase path, tools, docs)

Every session loads `memory/MEMORY.md` (the index) + the files it points to. The memory grows across sessions — facts learned in Tranche 2 are available in Tranche 3.

## The "Setting B" concept

External orientation material (product docs, pitch decks, technical papers, competitor research) goes in `setting-b/` as a manifest — pointers to files, not copies. Setting B material informs Survey but **never appears in Findings citations**. Findings cite source code only.

## The Karpathy insight made concrete

> "Don't just write docs for humans. Write docs that AI can read — so AI can help humans code faster." — Andrej Karpathy

Without a KB: a developer asks AI "how does X work?" → AI reads thousands of files (slow, lossy, may miss the known-bug context) or guesses.

With the KB: AI consults the papers → cites `file.java:304-326` with the exact finding number → flags the known bug from Finding F2 → recommends the fix from Recommendation R1. Grounded, fast, compounding.

## The compounding claim

Each tranche produces a POSTMORTEM. The POSTMORTEM surfaces friction points and proposes Skill deltas. Deltas get folded into `build-llm-wiki/workflow.md`. The next tranche benefits.

Observed in practice on a single codebase:
- Tranche 1: ~6 hours setup + ~4 hours drafting, 12K words, 1 false start
- Tranche 2: 0 setup + ~2 hours drafting, 6.7K words, 0 false starts
- Tranche 5: 0 setup + ~1.5 hours drafting, 4.8K words, 0 false starts

Same analytical density (6 findings, 5 recommendations per tranche) with steadily less bulk. The factory works.

## Scaling beyond one codebase

Each codebase gets its own wiki + engagement. Airtable bases can be per-codebase (Q-005 decision: full isolation). Ticket prefixes differentiate across shared bases (if that pattern is preferred).

The Skills install once per operator. They work on any codebase.
