# Getting Started — 10-minute walkthrough

This walks you from a cold install to your first paper on any codebase.

## 0. Install (one-time)

```bash
git clone https://github.com/timolabs-ai/repo-mind.git ~/factory
cd ~/factory
./install.sh
```

This copies 2 Skills into `~/.claude/skills/`. Verify:

```bash
ls ~/.claude/skills/
# should show: build-llm-wiki  onboard-codebase
```

## 1. Onboard a codebase

Pick any codebase you want to analyze. The factory works with Java, Python, Node, TypeScript, Go, Rust, or any combination.

```bash
cd /path/to/some-codebase
claude   # open Claude Code session in the codebase root
```

Inside Claude Code:

```
/onboard-codebase .
```

The Skill will:

1. Detect the tech stack (checks for pom.xml / package.json / pyproject.toml / etc.)
2. Ask where the wiki folder should go (sibling of source recommended if source is read-only)
3. Write `.mcp.json` (Repomix always; JavaLens if Java detected)
4. Write `.repomixignore` (language-appropriate template + a chance to add codebase-specific exclusions)
5. Offer to bootstrap engagement infrastructure — tickets/, memory/, tools/, git hooks — from the factory's `engagement-template/`
6. Run a security pre-flight grep for hardcoded keys
7. Print a pre-flight checklist

When asked where engagement infra goes:
- **(A) Sibling of source** — wiki + source live side by side with shared tooling
- **(B) Inside the wiki dir** — wiki holds all tooling, source stays completely untouched (recommended if source is read-only or has its own separate git repo)
- **(C) Skip** — just write MCP config, don't create engagement infra yet

Most use cases: pick (B).

## 2. Fill in Linear credentials

The engagement ships with `tools/linear.env.example`. Copy it to `tools/linear.env` and fill in:

```
LINEAR_API_KEY=lin_api_........................
LINEAR_TEAM_KEY=RM
LINEAR_TEAM_NAME=repo-mind
# LINEAR_PROJECT_NAME=my-engagement   # optional; defaults to cwd basename
```

Get your Personal API key at [linear.app/settings/api](https://linear.app/settings/api) → **Personal API keys** → **Create new**.

The first run bootstraps the Linear workspace — creates the team (if missing), 6 workflow states (Triage / Ready / In Progress / In Review / Resolved / Closed), issue type labels, and a Project for this engagement:

```bash
python3 tools/linear_sync.py init
```

Verify with:

```bash
python3 tools/linear_sync.py verify   # counts issues per label category
```

> **Team model:** one shared team (default `RM` / "repo-mind") holds issues across all your engagements. Each engagement becomes a **Project** inside that team. Set `LINEAR_PROJECT_NAME` to override the default (cwd basename).
>
> **Direction:** git → Linear only (push). Markdown files are the source of truth; Linear edits get overwritten on the next commit. Use Linear as the cockpit view, not the editor.
>
> **Legacy Airtable backend** — if you already have an Airtable-based engagement running, `tools/airtable_sync.py` still works. New engagements default to Linear.

## 3. Initialize git (so the hooks work)

```bash
cd /path/to/wiki-dir
git init
git config user.name "your-name"
git config user.email "you@example.com"
git config core.hooksPath .githooks
git add .
git commit -m "bootstrap: engagement root"
```

> **The wiki is its own git repository** — separate from the source codebase's git. This is intentional: the source stays untouched (no factory-generated files pollute the source's git history), and the wiki's git history is its own engagement log. The two repos live side-by-side (`/path/to/source/` + `/path/to/source-wiki/`) and don't share history.
>
> To publish the wiki to its own GitHub remote:
> ```bash
> cd /path/to/wiki-dir
> gh repo create <owner>/<codebase>-wiki --private --source=. --remote=origin --push
> ```
> Keep the wiki repo private initially — findings can include sensitive architectural detail until you've reviewed them for publication.

The hooks:
- **pre-commit**: validates all ticket/memory/decision files parse cleanly (via `tools/ticket_parsers.py validate`) + scans for staged credentials (Linear API keys, PATs, private keys)
- **post-commit**: auto-pushes to Linear when `tickets/` or `memory/` change (falls back to Airtable if that's the backend configured)

## 4. First tranche — run /build-llm-wiki

```bash
cd /path/to/wiki-dir
claude
/build-llm-wiki .
```

The Skill runs the 7-step per-tranche cycle:

1. **Survey** — AI explores the codebase looking for the most architecturally significant cluster
2. **Confirm gate** — Skill pauses; you review and approve the cluster pick
3. **Draft** — AI writes the 8-section paper (abstract, intro, background, methodology, data, findings, discussion, recommendations, references)
4. **Interview** — AI asks you questions that only the team can answer (severity gates, historical context)
5. **Patch** — Updates the paper based on your answers
6. **Update** — Writes the tickets into tickets/open/
7. **Stress-test** — Verifies the paper can answer the questions it raised

First tranche takes ~2 hours. Subsequent tranches are faster — each POSTMORTEM feeds back into the Skill's workflow.

## 5. When you return to an engagement after a gap

After a few days or weeks away, orient yourself from the wiki root:

```bash
cd /path/to/wiki-dir
cat GUIDED-TOUR.md          # top-level walkthrough, the first file to open
cat POSTMORTEM.md           # last tranche's reflection — what still needs fixing
ls tickets/open/            # what's still open
git log --oneline -10       # what's changed recently
```

If Linear is configured, the engagement's Linear project has the same picture in a dashboard view.

---

## What to expect

- **First codebase:** 6 hours of setup + drafting for the first tranche. 4-5 tranches over a couple of days produces ~5 papers, 30 findings, a handful of critical bugs in most legacy codebases.
- **Second codebase:** setup drops to zero (the factory is installed). First tranche ~2 hours. Same rigor, less bulk because lessons compound.
- **Nth codebase:** the KB grows across all of them. Every paper every codebase references finds a new home.

---

## Troubleshooting

- **`orchestrator.py` throws "ENGAGEMENT_ROOT not found":** you're running it outside an engagement dir. `cd` into your wiki folder first.
- **Linear push fails (401/403):** API key is invalid, expired, or points at the wrong workspace. Re-check `tools/linear.env` and regenerate the key at [linear.app/settings/api](https://linear.app/settings/api).
- **Linear push fails (team not found):** `LINEAR_TEAM_KEY` in `linear.env` doesn't match any team. Run `python3 tools/linear_sync.py init` to create it.
- **Legacy Airtable push fails (403):** PAT scopes. Check you have `schema.bases:write` for init and `data.records:write` for push.
- **`npx repomix` first-run is slow:** it's installing. Subsequent runs use the cache.
- **JavaLens not triggering:** check `JAVA_HOME` in `.mcp.json` points to a valid JDK install. `brew install openjdk@21` if needed.

---

See [ARCHITECTURE.md](./ARCHITECTURE.md) for how the pipeline works end to end.
