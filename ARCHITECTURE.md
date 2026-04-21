# Architecture

How the pipeline actually works. Read after `GETTING_STARTED.md` if you want to understand why each piece is shaped the way it is.

## The four surfaces

Any engagement touches four surfaces:

- **Git** (machine truth) — every ticket, decision, memory, and paper update is a commit. Ticket IDs are allocated from git history. Nothing can be lost or disputed.
- **Linear** (team cockpit) — GraphQL-backed board auto-populated from git. Workflow states, labels, priorities, assignees — the team works issues in Linear; Linear edits get overwritten on the next commit. Push-only v1: if Linear and git disagree, git wins.
- **File system** (editing) — the wiki lives as markdown files in a directory tree. Edit in any editor (Obsidian, VSCode, etc.). Wiki links work across papers.
- **MkDocs** (optional publish) — turns the wiki into a searchable static site for client delivery.

Git owns the truth. Linear owns the view. Editor edits. MkDocs publishes.

*Airtable is supported as a legacy backend (`tools/airtable_sync.py`) for engagements bootstrapped before 2026-04-21. New engagements default to Linear.*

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

### Two-git-repos pattern

Every repo-mind engagement uses **two separate git repositories**, living as siblings:

```
/path/to/<codebase>/         ← source codebase, its own git, UNTOUCHED by the factory
/path/to/<codebase>-wiki/    ← engagement root, its own git, owned by repo-mind
```

This is intentional and load-bearing. Three reasons:

1. **Source immutability** — the factory never modifies the source's git history. Papers, tickets, memory, POSTMORTEMs all land in the wiki. The source team's workflow is unaffected by running the factory.
2. **Independent publication** — the wiki can be pushed to its own GitHub remote (`<owner>/<codebase>-wiki`) and made public/private independently of the source. Useful when the source is closed but the findings can be shared.
3. **Independent retention** — the wiki's history is engagement-scoped. When the engagement ends, the wiki can be archived without touching source. When the source is archived, the wiki's findings remain retrievable.

`/onboard-codebase` creates the wiki directory and optionally `git init`s it. `GETTING_STARTED.md` covers publishing the wiki to its own GitHub remote.

When `/onboard-codebase` bootstraps a new engagement, it copies `skills/onboard-codebase/engagement-template/` to the target location. The template contains:

- `tools/orchestrator.py` — ticket allocation, triage, sync orchestration. Uses `fcntl.flock` for multi-terminal safety. Path-parameterized via `__file__` — works from any location.
- `tools/linear_sync.py` — push-only markdown → Linear mirror. One team + Projects per engagement; three issue categories (tickets, decisions, memory).
- `tools/ticket_parsers.py` — backend-agnostic parsers for tickets/memory/decisions. Imported by `linear_sync.py`; also exposes a `validate` CLI used by the pre-commit hook.
- `tools/linear.env.example` — placeholder credentials; rename to `linear.env` after filling in.
- `tools/airtable_sync.py` + `tools/airtable.env.example` — legacy Airtable backend (deprecated 2026-04-21; retained for pre-existing engagements).
- `.githooks/pre-commit` — validates parsers + scans for staged credentials.
- `.githooks/post-commit` — auto-pushes to Linear (or Airtable, if that's still configured) when tickets/ or memory/ change.
- `tickets/{open,triage,resolved,decisions}/` — four lifecycle buckets.
- `tickets/TEMPLATE.md` — the standard ticket format.
- `memory/TEMPLATE.md` — the standard memory format.
- `.gitignore` — blocks `tools/linear.env` + `tools/airtable.env` at the top (double-guard).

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

Each codebase gets its own wiki + engagement. Linear uses a single shared team (`RM`) with a Project per engagement — cross-engagement reporting is easy, and the team's workflow states/labels are defined once. For legacy Airtable engagements, per-codebase bases are still supported (Q-005 decision: full isolation).

The Skills install once per operator. They work on any codebase.
