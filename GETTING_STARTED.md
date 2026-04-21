# Getting Started — 10-minute walkthrough

This walks you from a cold install to your first paper on any codebase.

## 0. Install (one-time)

```bash
git clone https://github.com/timolabs-ai/repo-mind.git ~/factory
cd ~/factory
./install.sh
```

This copies 3 Skills into `~/.claude/skills/`. Verify:

```bash
ls ~/.claude/skills/
# should show: build-llm-wiki  cockpit  onboard-codebase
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

## 2. Fill in Airtable credentials

The engagement ships with `tools/airtable.env.example`. Copy it to `tools/airtable.env` and fill in:

```
AIRTABLE_PAT=pat.......
AIRTABLE_BASE_ID=app.......
AIRTABLE_TABLE_TICKETS=Tickets
AIRTABLE_TABLE_DECISIONS=Decisions
AIRTABLE_TABLE_MEMORY=Memory
```

Get your PAT at [airtable.com/create/tokens](https://airtable.com/create/tokens) with scopes:
- `data.records:read`
- `data.records:write`
- `schema.bases:write`

Base ID is the first URL segment after `airtable.com/` when viewing your base.

Then create the 3 tables in your base:

```bash
python3 tools/airtable_sync.py init
```

Verify with:

```bash
python3 tools/airtable_sync.py verify   # should show 0 records in each
```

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

The hooks:
- **pre-commit**: validates all ticket/memory/decision files parse cleanly + scans for staged credentials
- **post-commit**: auto-pushes to Airtable when tickets/ or memory/ change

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

## 5. When you're not sure what's next — /cockpit

```bash
cd /path/to/wiki-dir
claude
/cockpit
```

The cockpit reads your engagement state, shows a 4-bullet radar sweep, and proposes one recommended action with 2-3 alternatives. It works in any engagement that follows the factory layout.

---

## What to expect

- **First codebase:** 6 hours of setup + drafting for the first tranche. 4-5 tranches over a couple of days produces ~5 papers, 30 findings, a handful of critical bugs in most legacy codebases.
- **Second codebase:** setup drops to zero (the factory is installed). First tranche ~2 hours. Same rigor, less bulk because lessons compound.
- **Nth codebase:** the KB grows across all of them. Every paper every codebase references finds a new home.

---

## Troubleshooting

- **`orchestrator.py` throws "ENGAGEMENT_ROOT not found":** you're running it outside an engagement dir. `cd` into your wiki folder first.
- **Airtable push fails (403):** PAT scopes. Check you have `schema.bases:write` for init and `data.records:write` for push.
- **`npx repomix` first-run is slow:** it's installing. Subsequent runs use the cache.
- **JavaLens not triggering:** check `JAVA_HOME` in `.mcp.json` points to a valid JDK install. `brew install openjdk@21` if needed.

---

See [ARCHITECTURE.md](./ARCHITECTURE.md) for how the pipeline works end to end.
