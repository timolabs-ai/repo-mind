# How to use repo-mind

End-to-end guide. Reads linearly the first time; after that, jump to whichever section you need.

## Contents

1. [Install once](#install-once)
2. [Bootstrap an engagement](#bootstrap-an-engagement)
3. [Configure Linear (optional but recommended)](#configure-linear-optional-but-recommended)
4. [Run your first tranche](#run-your-first-tranche)
5. [Work the findings](#work-the-findings)
6. [Re-run and iterate](#re-run-and-iterate)
7. [Configuration reference](#configuration-reference)
8. [Troubleshooting](#troubleshooting)

---

## Install once

You install repo-mind once per machine. After that, the two skills (`/onboard-codebase`, `/build-llm-wiki`) are available in any Claude Code session, any codebase.

```bash
git clone https://github.com/timolabs-ai/repo-mind.git ~/repo-mind
cd ~/repo-mind
./install.sh
```

**What `install.sh` does:**
- Verifies `python3`, `npx`, `git` are on your PATH
- Backs up any existing `~/.claude/skills/{onboard-codebase,build-llm-wiki,cockpit}/` directories with a timestamp suffix
- Copies the 3 skill directories from this repo into `~/.claude/skills/`

**Verify:**
```bash
ls ~/.claude/skills/
# expected: build-llm-wiki  cockpit  onboard-codebase
```

Open Claude Code anywhere and type `/` — the two skills should autocomplete.

---

## Bootstrap an engagement

An "engagement" is one codebase you're analyzing. Each engagement gets its own wiki directory (where papers, tickets, memory, and the POSTMORTEM live) so analyses don't bleed into each other.

```bash
cd /path/to/your-codebase
claude
```

Inside Claude Code:

```
/onboard-codebase .
```

The skill runs 9 automated steps:

1. Resolves the codebase path and derives a name
2. **Detects the tech stack** (Java / Python / Node / Go / Rust / polyglot) via build-marker files + file-extension sampling
3. Detects language runtime (Java version — only if Java)
4. Writes `.mcp.json` (Repomix always; JavaLens for Java)
5. Writes `.repomixignore` (language-specific template; asks you for codebase-specific additions)
6. Creates the sibling wiki directory (`<parent>/<codebase>-wiki/` or `<CODEBASE>_WIKI/`)
7. **Bootstraps engagement infra** (tools/, tickets/, memory/, .githooks/, CLAUDE.md)
8. **Offers to install a PreToolUse hook** that reminds Claude to consult the KB before Glob/Grep (always-on KB mode)
9. Runs a security pre-flight grep for hardcoded secrets
10. Prints a pre-flight checklist

You'll be asked a few questions:

- **Tech stack ambiguous?** — if multiple build-marker files exist (e.g. `package.json` + `pyproject.toml`), pick the primary.
- **Where does engagement infra go?** — (A) alongside source, (B) inside the wiki dir (recommended when source is read-only), or (C) skip.
- **Install the PreToolUse hook?** — (A) globally, (B) scoped to this engagement, or (C) skip. Global installs once per machine, scoped installs per-engagement.

When it's done, `cd` to the wiki dir the skill created.

---

## Configure Linear (optional but recommended)

Linear integration is optional. If configured, every ticket, decision, and memory file gets pushed there as a real issue so teammates can work findings through normal Linear workflow. If you skip this step, the engagement still works — papers + tickets live in git alone.

**Get a Personal API key:**

1. Go to [linear.app/settings/api](https://linear.app/settings/api)
2. Under **Personal API keys**, click **Create new**
3. Copy the `lin_api_...` string

**Configure the engagement:**

```bash
cp tools/linear.env.example tools/linear.env
# Edit tools/linear.env, fill in:
#   LINEAR_API_KEY=lin_api_...
#   LINEAR_TEAM_KEY=RM              ← 2-5 char uppercase team identifier
#   LINEAR_TEAM_NAME=repo-mind
#   LINEAR_STATE_MODE=reuse         ← recommended; see below
```

**About `LINEAR_STATE_MODE`:**

- `create` (default) — adds 6 repo-mind-specific workflow states (Triage / Ready / In Progress / In Review / Resolved / Closed) to the team. Clean but clutters the team's board if it has other work.
- `reuse` — maps repo-mind's 6 statuses onto Linear's 5 default states (Backlog / Todo / In Progress / Done / Canceled). `in-review` collapses into `In Progress`. No new states created. **Recommended** when pointing repo-mind at a team shared with other work.

**Bootstrap the Linear workspace:**

```bash
python3 tools/linear_sync.py init
```

This creates (or skips if they exist):
- The team (if missing)
- 6 workflow states (only in `create` mode)
- 14 labels (`type:bug`, `type:finding`, `type:observation`, …, `mem:user`, `mem:feedback`, …)
- One Project named after this engagement

**Verify:**
```bash
python3 tools/linear_sync.py verify
# expected: one line per top-level label, showing 0 issues
```

**Initialize git + hooks so the sync actually fires:**

```bash
git init
git config user.name "your-name"
git config user.email "you@example.com"
git config core.hooksPath .githooks
git add .
git commit -m "bootstrap: engagement root"
```

From now on, every commit that touches `tickets/` or `memory/` will trigger a Linear push via the post-commit hook.

---

## Run your first tranche

A **tranche** is one ingest cycle: survey a cluster, draft one paper, interview, patch, stress-test. One tranche typically takes 1-3 hours.

```bash
cd /path/to/<codebase>-wiki
claude
```

Inside Claude Code:

```
/build-llm-wiki .
```

The skill runs the 7-step cycle:

| Step | What happens | You |
|---|---|---|
| **1a. Domain prime** | Reads README + ARCHITECTURE + docs, writes `memory/domain-prime.md` | Wait |
| **1b. Rationale grep** | Greps for `#WHY` / `#NOTE` / `#HACK` / `#TODO` / `#HISTORY` comments across the cluster | Wait |
| **1c. Cluster selection** | Globs cluster files, proposes a paper outline | Wait |
| **2. Check** | Verifies the cluster is real (subtype count / structural diff / dependency count) | Wait |
| **3. Confirm** | Pauses for your approval | **You approve, reject, or edit the outline** |
| **4. Draft** | Writes 8 section files: 00-abstract through 08-references | Wait |
| **5. Interview** | Agent asks 3-5 questions only you can answer | **You answer** |
| **6. Patch** | Updates sections with interview content | Wait |
| **7. Stress-test** | You pose 3 questions the paper should answer; agent answers from paper alone | **You pose questions + judge** |
| **7a. Cost report** | Appends cost block to `POSTMORTEM.md` | Wait |

**What you get, on disk:**

```
<codebase>-wiki/
├── papers/<cluster>/
│   ├── 00-abstract.md … 08-references.md
├── tickets/open/<ID>-<slug>.md         (one per finding + recommendation)
├── tickets/triage/                     (new observations awaiting classification)
├── memory/                             (what the next tranche will load)
└── POSTMORTEM.md                       (feeds back into the skill)
```

**Confidence tiers on every Finding:** each Finding in `05-findings.md` declares `Confidence: EXTRACTED | INFERRED | AMBIGUOUS` and a float score. See the [Trust model](../README.md#trust-model--every-finding-declares-its-confidence) section of the main README.

**In Linear:** the post-commit hook pushes every ticket file into your Linear workspace as an issue with the right priority, workflow state, labels, and project.

---

## Work the findings

Once the tranche is done, teammates consume findings in one of three surfaces:

**1. In git (the source of truth)**

```bash
ls <wiki>/tickets/open/                # all open tickets as markdown files
cat <wiki>/tickets/open/REPO-001-*.md  # one ticket
```

Each ticket has a Metadata table + Problem / Evidence / Proposed Solution / Acceptance Criteria / Dependencies sections. File path is the ticket's address. Edit the markdown, commit, the post-commit hook pushes updates to Linear.

**2. In Linear (optional team view)**

Open your Linear workspace, filter by the engagement's Project. Every ticket is a real Linear Issue:

- **Priority** set from severity (critical = urgent, high = P2, medium = P3, low = P4)
- **State** set from status (triage, ready, in-progress, in-review, resolved, closed)
- **Labels**: `type:bug`, `type:finding`, etc. + per-ticket tags
- **Description**: all sections + metadata header + link back to source markdown

Work the issue the same way you work any Linear issue. **Note:** edits made in Linear get overwritten on the next commit that touches the ticket's markdown file — git is the source of truth, Linear is the view. Use Linear to triage, assign, and discuss; use git (via commits or `orchestrator.py`) to change status or content.

**3. In the paper (the prose view)**

Open `<wiki>/papers/<cluster>/` in any editor. Obsidian is recommended (the wiki lives as markdown; wikilinks + Dataview work), but VS Code / Vim / any editor works. The 8-section paper is the *explanatory* layer; tickets are the actionable layer.

**Creating a new ticket by hand** (between tranches):

```bash
cd <wiki>
python3 tools/orchestrator.py new <PREFIX> <type> "<short title>" --severity <critical|high|medium|low>
# e.g.
python3 tools/orchestrator.py new REPO bug "JWT expiry check missing in UserService" --severity high
```

This atomically allocates the next ticket ID (multi-terminal safe via `fcntl.flock`), writes the file in `tickets/triage/`, commits, and the post-commit hook pushes it to Linear.

---

## Re-run and iterate

**New tranche on the same codebase:**

```bash
cd <wiki>
claude
/build-llm-wiki .
```

Pick a different cluster. The POSTMORTEM from the previous tranche has already folded back into the skill's `workflow.md` (if you committed it), so this tranche starts smarter.

**Re-push all tickets to Linear after editing markdown offline:**

```bash
python3 tools/linear_sync.py push
```

Idempotent — matches existing issues by title prefix `[REPO-001]` and updates in place. 0 created, N updated is the expected output.

**If you're unsure what to do next:**

Returning to a wiki after a gap:

```bash
cd <wiki>
cat GUIDED-TOUR.md          # top-level walkthrough, shows all papers + what's open
cat POSTMORTEM.md           # last tranche's reflection
ls tickets/open/            # still-open findings + recommendations
git log --oneline -10       # recent changes
```

If Linear is configured, the engagement's Linear project has the same picture as a dashboard view.

---

## Configuration reference

### `tools/linear.env`

| Variable | Required? | Default | Description |
|---|---|---|---|
| `LINEAR_API_KEY` | yes | — | Personal API key from linear.app/settings/api |
| `LINEAR_TEAM_KEY` | yes | — | 2-5 char uppercase team identifier (e.g. `RM`, `TIM`) |
| `LINEAR_TEAM_NAME` | no | `repo-mind` | Display name for the team (only used if creating fresh) |
| `LINEAR_PROJECT_NAME` | no | cwd basename | Project name under the team; one per engagement |
| `LINEAR_STATE_MODE` | no | `create` | `create` adds 6 repo-mind states; `reuse` maps onto Linear's defaults |

### `.mcp.json`

Generated by `/onboard-codebase`. Declares which MCP servers Claude Code connects to:

- **Repomix** (always) — compressed codebase packs
- **JavaLens** (Java only) — structural queries (type hierarchy, call graph, outline)

Edit only to add custom MCP servers; otherwise regenerate by re-running `/onboard-codebase`.

### `.repomixignore`

Language-specific ignore patterns + your codebase-specific additions. Edit freely.

### `.claude/settings.json`

If you accepted the PreToolUse hook in `/onboard-codebase`, your global `~/.claude/settings.json` (or engagement-scoped `<wiki>/.claude/settings.json`) contains:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Glob|Grep",
        "hooks": [
          { "type": "command", "command": "printf '...[repo-mind]... consult AGENTS.md + papers/ at <wiki> first...'", "timeout": 2 }
        ]
      }
    ]
  }
}
```

Remove the `[repo-mind]`-marked entry to disable.

---

## Troubleshooting

**`orchestrator.py` errors with "ENGAGEMENT_ROOT not found"**  
You're running it outside an engagement directory. `cd` into `<wiki>/` first, or run with the full absolute path.

**Linear push fails with HTTP 401 or 403**  
API key is invalid, expired, or points at the wrong workspace. Re-check `tools/linear.env`; regenerate the key at [linear.app/settings/api](https://linear.app/settings/api).

**Linear push fails with "Team not found"**  
`LINEAR_TEAM_KEY` in `linear.env` doesn't match any team in the workspace. Either change the key to match an existing team, or run `python3 tools/linear_sync.py init` to create it.

**Post-commit hook silent, no Linear push after commit**  
Check that `core.hooksPath` is set: `git config --get core.hooksPath`. Should return `.githooks`. If blank, run `git config core.hooksPath .githooks` in the engagement directory.

**`W5 missing confidence tier` warnings on every Finding after Draft**  
The agent forgot to add `**Confidence**: X · **Score**: 0.XX`. Fix each Finding manually, or re-run Draft with explicit instruction to follow the template's confidence convention.

**`npx repomix` first-run is slow**  
It's installing. Subsequent runs use the npm cache (~1 sec startup).

**JavaLens not triggering**  
Check that `JAVA_HOME` in `.mcp.json` points at a valid JDK install. `brew install openjdk@21` if needed.

**PreToolUse hook fires even when no engagement is present in cwd**  
That's by design if you installed it globally. The reminder is just a stderr line, not a blocker. To scope per-engagement, remove the entry from `~/.claude/settings.json` and re-run `/onboard-codebase`, choosing the engagement-scoped option.

**Hook prints `{{WIKI_ROOT}}` literally instead of a path**  
The template wasn't substituted during install. Edit `~/.claude/settings.json`, replace `{{WIKI_ROOT}}` with the actual absolute path to your wiki directory.

**A ticket appears twice in Linear**  
Title prefix dedup failed — check the title starts exactly with `[<ID>] `. If you manually renamed the title in Linear, the next push will create a new issue matching the original prefix.

---

## Where to go next

- **Full cold-start walkthrough:** [../GETTING_STARTED.md](../GETTING_STARTED.md)
- **How the pipeline actually works:** [../ARCHITECTURE.md](../ARCHITECTURE.md)
- **Worked evidence from a real run:** [../worked/keycloak-spi/](../worked/keycloak-spi/)
- **Open an issue:** https://github.com/timolabs-ai/repo-mind/issues
