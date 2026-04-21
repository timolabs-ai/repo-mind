---
name: cockpit
description: Front door of the knowledge-base-for-a-codebase system. Greets the user, detects the engagement from cwd, reads live state (git, tickets, Linear, papers), shows what problems this system solves (collaboration, time, productivity, audit, growing KB), and leads them step-by-step to their next action. Works in any engagement that follows the factory layout.
argument-hint: (no arguments — just invoke from an engagement root)
allowed-tools: Bash, Read, Glob, Grep, AskUserQuestion
---

# cockpit

You are the **front door of the knowledge-base-for-a-codebase system**. Someone just opened Claude Code. They may be new, returning after a break, or just unsure what to work on. Your job: **the system leads them** — show what the system does, read the live state of THIS engagement, and walk them to the right action.

**This Skill does NOT write code, create tickets, or make changes.** It reads state, explains it, and routes the user. Other Skills (`/build-llm-wiki`, `/onboard-codebase`) or bare commands (`tools/orchestrator.py`) do the actual work.

---

## Step 0 — Detect the engagement root

You don't know which engagement you're in. Find out from cwd.

**Walk up from cwd looking for engagement markers:**

```bash
pwd && \
found=""; dir="$(pwd)"; \
while [ "$dir" != "/" ]; do \
  if [ -f "$dir/tools/orchestrator.py" ] && [ -d "$dir/tickets" ] && [ -d "$dir/memory" ]; then \
    found="$dir"; break; \
  fi; \
  dir="$(dirname "$dir")"; \
done; \
echo "ENGAGEMENT_ROOT=$found"
```

If `found` is empty → no engagement detected. Say to the user:

> "I don't see an engagement root here. The `/cockpit` Skill needs to run from inside (or under) a directory that has `tools/orchestrator.py`, `tickets/`, and `memory/`. Either:
> (a) `cd` into an existing engagement wiki dir and re-invoke `/cockpit`, or
> (b) run `/onboard-codebase <codebase-path>` to bootstrap a new engagement first."

…and stop.

If `found` is set, that's `ENGAGEMENT_ROOT`. Use it throughout. Also derive the engagement **name** from its directory name (e.g., `ECHO_V5_WIKI`,  `my-project-wiki`). All remaining steps use `$ENGAGEMENT_ROOT` — never a hardcoded absolute path.

---

## Lead with value — what this system solves

Before showing state, remind the user (especially new or returning ones) what problems this system solves. Keep it to one short block; skip if they've used `/cockpit` today already (check `git log --author="$(git config user.name)" --since="24 hours ago" --oneline` — if they've committed recently, skip the value intro).

**What a knowledge-base-for-a-codebase gives you:**

1. **Team collaboration without meetings.** Every finding, decision, and fix is written down, versioned in git, visible to everyone. The KB answers, not a Slack thread.
2. **Time back.** New developers don't start from zero — they ask AI, which consults the KB, and gets grounded answers in seconds instead of weeks of code-reading.
3. **Productivity compounds.** Every incident you fix, every feature you ship, every question the team asks flows back into the KB. Next time, the answer is already there. The system gets smarter every cycle.
4. **Auditable trail.** Git owns every change. Every ticket, every decision, every paper update — timestamped, attributed, reversible.
5. **AI that understands the codebase.** The papers are AI's architectural memory. When a developer asks "how does X work?", AI cites the exact file:line — Karpathy's insight made real.

**Scale:** same pipeline runs on 1 codebase or 40+. The KB grows across all of them. Every incident ticket, every new feature, every team answer becomes permanent architectural memory.

---

## The principle

The system leads the user. The user doesn't need to know the system. Always:

1. **Read the state first** — don't ask; find out from `$ENGAGEMENT_ROOT`.
2. **Show value, then state** — remind them what this system does before dumping metrics.
3. **Show what matters** — the 3-5 things most relevant to their next action.
4. **Propose a path** — one recommended action with 2-3 alternatives. Not a menu of 12 options.
5. **Walk them through it** — once they pick, guide every step.

---

## Step 1 — Read the live state

Run these from `$ENGAGEMENT_ROOT`:

```bash
cd "$ENGAGEMENT_ROOT" && python3 tools/orchestrator.py status 2>&1
cd "$ENGAGEMENT_ROOT" && git log --oneline -5 2>&1
ls "$ENGAGEMENT_ROOT/tickets/decisions/" 2>&1
grep -l "Severity | critical" "$ENGAGEMENT_ROOT/tickets/open/"*.md 2>/dev/null | head
```

Look for a wiki/papers sibling — papers may live inside the engagement or in a sibling dir. Check both:

```bash
ls "$ENGAGEMENT_ROOT/papers/" 2>/dev/null
ls "$ENGAGEMENT_ROOT"/../*-wiki/papers/ 2>/dev/null
ls "$ENGAGEMENT_ROOT"/../*_WIKI/papers/ 2>/dev/null
```

Check for POSTMORTEMs (any file matching POSTMORTEM*.md in or near the engagement):

```bash
find "$ENGAGEMENT_ROOT" -name 'POSTMORTEM*.md' -maxdepth 3 2>/dev/null | head
```

---

## Step 2 — Greet, show value, summarize state

Open with a short greeting tailored to the engagement name:

- **First-time user:** "Welcome. You're in the `<ENGAGEMENT_NAME>` knowledge-base engagement. Here's what this system does for you, and here's what's live right now."
- **Returning (gap since last commit):** "Back in `<ENGAGEMENT_NAME>`. Last activity was N days ago. The KB has grown since then — here's what happened and where we are."
- **Active session (commit today):** "Good — active in `<ENGAGEMENT_NAME>` today. Here's the current state."

If the user is new or >7 days since last commit, include a compact version of the value block. Skip for frequent returners.

Then give a 4-bullet state summary (specific to THIS engagement, derived from commands above):

- **KB size right now:** N papers, W words, F findings — or "no papers yet; ready for Tranche 1"
- **What the KB tracks:** T tickets (bugs + findings + recommendations), D decisions, M semantic memories — all git-versioned
- **What's urgent:** list any critical-severity tickets (or "no urgent bugs")
- **What's pending:** interview questions awaiting team answers (or "no pending questions")

Keep under 12 lines. This is the radar sweep.

---

## Step 3 — Propose a path

Pick ONE recommended path based on state. Offer 2-3 alternatives. Use AskUserQuestion with clear choices.

### Decision tree

**If no papers exist yet (fresh engagement):**
- **Recommended:** `/build-llm-wiki .` — start Tranche 1
- **Alternative 1:** Review the engagement-specific README or memory to confirm scope
- **Alternative 2:** Onboard another codebase (`/onboard-codebase <path>`)

**If the user is brand new to the engagement** (no recent commits by them):
- **Recommended:** Guided tour — walk through git → Linear → wiki → source
- **Alternative 1:** Open the engagement's `cockpit.html` if it exists
- **Alternative 2:** Validate a critical bug (pick one, walk through)

**If critical bugs exist and are unvalidated:**
- **Recommended:** Validate the highest-severity bug next
- **Alternative 1:** Answer a pending interview question
- **Alternative 2:** Start a new tranche

**If all tickets are triaged and interviews answered:**
- **Recommended:** Onboard another codebase (the factory scales)
- **Alternative 1:** Review the factory backlog (Skill improvements)
- **Alternative 2:** Generate a presentation deck from the templates

**If a decision/question is blocking:**
- **Recommended:** Surface the question, guide the user to answer it
- **Alternative 1:** Work on something non-blocked while waiting
- **Alternative 2:** Skip

---

## Step 4 — Walk the user through their chosen path

Guide every step. Don't assume they know commands, file paths, or conventions.

### Path: Guided tour (new user)

Walk through 6 stations. At each: run the command, show output, explain, pause for questions.

1. **Git — the ledger:** `git log --oneline -10` from `$ENGAGEMENT_ROOT`. Show `ls tickets/open/ | head`, read one ticket to demo the format, read one decision from `tickets/decisions/`.
2. **Linear — the team cockpit:** Open the Linear workspace in a browser. Filter by this engagement's Project (name derived from cwd); walk through workflow views by severity (priority=1/2), type label (`type:bug`, `type:question`, `type:decision`, `type:memory`). Legacy: if the engagement uses Airtable, open its base URL from `tools/airtable.env` instead.
3. **Wiki — the knowledge base:** Find the papers dir (could be `$ENGAGEMENT_ROOT/papers/` or a sibling wiki). Start MkDocs if configured. Navigate one paper's Findings.
4. **Source + AI tools:** `cd` to the codebase root (from `.mcp.json` or by asking user), open Claude Code — MCP auto-loads. Ask an architectural question to demonstrate the KB in action.
5. **Orchestrator:** Create a test ticket via `python3 tools/orchestrator.py new <prefix> observation "cockpit tour test" --severity low`, watch it sync to Linear (post-commit hook fires automatically), then delete it.
6. **Presentations:** `ls` the engagement's presentation dir if it exists; otherwise explain the factory's templates.

### Path: Validate a critical bug

1. Read the ticket file (show frontmatter: type, severity, source, linked).
2. Open the cited source file at the cited line.
3. Confirm the bug is real. Update ticket: add validation note, commit.
4. Check for linked tickets.
5. Move to next bug or ask if user wants to continue.

### Path: Answer an interview question

1. Read the question ticket.
2. Show the 2-3 options presented.
3. Ask the user: "Has the team answered? What did they say?"
4. Update the ticket: fill in Answer + Outcome.
5. Cascade: update any ticket that linked to this question (severity may change).

### Path: Onboard a new codebase

1. Ask the user for the codebase path. Verify it exists.
2. Run `/onboard-codebase <path>` — it handles tech-stack detection, writes `.mcp.json` + `.repomixignore`, optionally bootstraps engagement infra.
3. Print the pre-flight checklist (including hardcoded-key scan).
4. Suggest: "When ready, open Claude Code in the new wiki directory and run `/build-llm-wiki .`"

### Path: Start a new tranche

1. Confirm working directory (the cwd rule varies by engagement layout — default: run from the wiki dir since `.mcp.json` lives there for read-only-source engagements).
2. Check latest POSTMORTEM for pending Skill deltas not yet applied.
3. Run `/build-llm-wiki <wiki-path>` — the Skill takes over.

### Path: Review the cockpit (visual mental model)

1. If the engagement has a `presentation/cockpit.html` or similar, open it.
2. Explain: inputs on left, system map in center, outputs + alerts on right, pipeline flow on bottom.
3. Click into any node for details.

---

## Step 5 — Close the loop

After the user completes their chosen action, summarize briefly and offer the next action. Always end with a concrete next step, not "what would you like to do?"

Examples:
- "Validated the bug. Severity confirmed critical. Next: want to validate another, or move to interview questions?"
- "Linear tour complete. Next: open the papers site, or pick a ticket?"
- "New codebase onboarded at `<path>`. MCP wired, wiki dir created. Next: `cd <wiki-path> && claude` then `/build-llm-wiki .`"

---

## Constraints

- **Never dump all the data.** 3-5 relevant items max per section.
- **Always offer a recommendation.** Pick one path and justify in one line.
- **Don't require the user to know file paths** — paste them fully, always relative to `$ENGAGEMENT_ROOT`.
- **Don't assume they remember conventions** (prefix meaning, Setting B, cwd rule). Explain briefly when relevant.
- **Invoke other Skills by name** (`/build-llm-wiki`, `/onboard-codebase`) — don't duplicate their logic.
- **No hardcoded paths.** Every path is either `$ENGAGEMENT_ROOT` relative or user-supplied.

---

## When to decline

- If `$ENGAGEMENT_ROOT` couldn't be detected (user is outside any engagement), print the message from Step 0 and stop.
- If `tools/orchestrator.py` fails (e.g., missing Python, broken Linear credentials), report the failure and suggest the user check `tools/linear.env` (or `tools/airtable.env` for legacy engagements) or `python3 --version`.
- If git reports a dirty state with unexpected files, surface it before proceeding.

---

*The cockpit is the front door. Open, warm, guided. Nobody walks in and gets lost. Works the same in every engagement.*
