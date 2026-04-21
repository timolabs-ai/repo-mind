---
name: build-llm-wiki
description: Scaffold a Karpathy-style consulting paper repository in a target folder. Each cluster becomes an arxiv-style paper with canonical sections. Beautiful Obsidian vault, git-versioned, publish verb for client-shareable subsets.
argument-hint: [target-folder]
allowed-tools: Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion
---

# build-llm-wiki

You are scaffolding and maintaining a **Karpathy-style LLM knowledge base** structured as an **arxiv-style paper repository** in a target folder. Each cluster of work becomes one rigorous paper with canonical sections (Abstract, Introduction, Background, Methodology, Data, Findings, Discussion, Recommendations, References, Appendix). The repository is opened in **Obsidian** for editing, **git-versioned**, and produces a **client-shareable subset** via a `publish` verb.

The user is a consultant who accumulates ~1 GB of artifacts per engagement (presentations, analysis, transcripts, strategy, code, training material). Without this wiki, every fresh Claude session starts from zero and none of that knowledge survives across conversations. With it, future sessions load `index.md` + `CLAUDE.md` first and instantly orient.

This Skill is reusable across engagements. The same workflow runs against any folder.

---

## When invoked

The user types `/build-llm-wiki <target-folder>` (or invokes you to maintain an existing wiki). Argument is in `$0` or `$ARGUMENTS`. If no argument, ask the user for the target folder path.

Read the following supporting files into your working memory **before** beginning:

- `workflow.md` — the per-tranche workflow (Survey → Confirm → Draft → Interview → Patch → Update → Stress-test)
- `granularity.md` — bounding rules (token budgets, paper count, section count, words per section)
- `publish.md` — the publish verb spec (filter + strip + assemble)

The templates you'll copy into the target are in `templates/`.

---

## Step 1 — Resolve target

1. Read `$0`. If empty, ask the user: "Which folder should I build the wiki for?"
2. Verify the folder exists with `ls`. If not, ask the user to confirm.
3. Determine the **wiki destination**:
   - If the target is *empty* or contains only a `.DS_Store`/similar, scaffold *in place* (the target itself becomes the wiki root).
   - If the target contains source material (the consulting work), create `<target>/wiki/` (or use `<target>/kaparthy/` if it already exists as an empty folder — check first).
   - **Always confirm the chosen wiki destination with the user before writing anything.**

## Step 2 — Preflight

Run quick checks:

```bash
git --version
ls -d ~/Library/Application\ Support/obsidian 2>/dev/null
```

- If `git` is missing: tell the user to install git (most Macs have it). Offer to continue without git, but warn that obsidian-git auto-commit won't work.
- If Obsidian is missing: tell the user to install from `obsidian.md` (free download). The Skill can still scaffold without Obsidian, but the editing experience won't be there.

Don't block on either — continue if the user says so.

## Step 3 — Survey the source folder

Inventory the source folder using Glob and Bash. You're looking for narrative content (markdown, presentations, documents, transcripts) — NOT for data files, code, or build artifacts.

```
File types to inventory:
  Markdown:      *.md, *.markdown
  Presentations: *.pptx, *.key, *.pdf
  Documents:     *.docx, *.txt
  Transcripts:   *transcript*, *meeting*
```

Group filenames into proposed **clusters** based on:
- Folder names (e.g., `analysis/`, `meetings/`, `strategy/`)
- Common prefixes (e.g., `Day1-*`, `Day2-*` → curriculum cluster)
- Project subfolders (each looks like a self-contained workstream)
- File themes from filenames

Flag sensitive files: `.env`, `*credentials*`, `*secret*`, `*api-key*`, large data files (`*.parquet`, `*.csv >50MB`, `*.xlsx`).

**Output**: a proposed cluster list, e.g.:
```
Proposed clusters:
  1. Ticket Intelligence — 4 source files (findings_report, execution_plan, action_items, ticket-intel pptx)
  2. Reference Spring Boot engagement — 15 hand-authored MDs in doc/
  3. Curriculum — Day 1-5 training material in curriculum/
  4. Strategy — Annual Plan FY27, board deck, action items
  5. Meetings — Sakash + Iswarya transcripts + 7 April session
```

## Step 4 — Ask the four onboarding questions

Use AskUserQuestion (not free-text questions). Four questions:

1. **Audience model**: Private / Shareable with client / Hybrid (private + shareable subset)
2. **First tranche cluster**: which of the proposed clusters to ingest first
3. **Knowledge injection**: per-tranche interview / standalone notes file / both
4. **Curation aggressiveness**: my proposed cut / more inclusive / tighter

Lock the answers in working memory. They drive everything that follows.

## Step 5 — Scaffold

Create the wiki destination structure:

```
<wiki>/
├── CLAUDE.md            ← copied from templates/CLAUDE.md
├── index.md             ← copied from templates/index.md (Dataview-driven)
├── log.md               ← copied from templates/log.md
├── .gitignore           ← copied from templates/.gitignore
├── .obsidian/
│   ├── appearance.json          ← copied from templates/obsidian/appearance.json
│   ├── community-plugins.json   ← copied from templates/obsidian/community-plugins.json
│   └── app.json                 ← copied from templates/obsidian/app.json
├── raw/                 ← empty; populated during ingest
└── papers/              ← empty; populated during ingest
```

Use `cp` via Bash for the copies. After scaffolding:

1. **Ask the user for permission to run `git init`** in the wiki destination. If yes:
   - `git init`
   - `git add .`
   - `git commit -m "scaffold: build-llm-wiki initial structure"`
2. **Print the Obsidian setup instructions, as an explicit checklist.** Listing plugins in `community-plugins.json` is NOT the same as installing and enabling them — the user has to do that by hand on first open. Print this verbatim:

   ```
   📖 Open in Obsidian:
       open -a Obsidian <wiki-path>

   ╔══════════════════════════════════════════════════════════════╗
   ║  ⚠️  After scaffold, in Obsidian (one-time setup):           ║
   ║                                                              ║
   ║  1. Click "Trust author and enable plugins" on first open.   ║
   ║  2. Settings → Appearance → Manage themes →                  ║
   ║     Install "Minimal" (kepano)                               ║
   ║  3. Settings → Community plugins → Browse →                  ║
   ║     Install: Dataview, Templater, Obsidian Git               ║
   ║  4. Settings → Community plugins → Installed →               ║
   ║     Toggle each plugin ON.                                   ║
   ║  5. Verify: open index.md → Dataview tables should render.   ║
   ║                                                              ║
   ║  Without steps 3+4, Dataview queries in index.md will not    ║
   ║  render, and obsidian-git will not auto-commit on save.      ║
   ╚══════════════════════════════════════════════════════════════╝
   ```

   Do NOT continue past this step until the user confirms Obsidian setup is done (or explicitly waives it for a headless workflow). Added after the vanna experiment tour where obsidian-git appeared configured but wasn't enabled, and a `Create backup` command silently created a note named `obsidian git create backup.md` instead. See POSTMORTEM delta #9.
3. **Append the first log entry** to `log.md`:
   ```
   ## YYYY-MM-DD — Wiki scaffolded
   - Source folder: <target>
   - Wiki destination: <wiki>
   - Audience model: <answer>
   - Curation cut: <answer>
   ```

## Step 6 — Run Tranche 1

Delegate to `workflow.md`. Read it now if you haven't already.

The output of Tranche 1 is **one paper** at `<wiki>/papers/<cluster-slug>/` with 6–10 numbered section files. Granularity is *discovered* during the Survey substep — you do not pre-commit to a section list.

## Step 7 — Open in Obsidian (optional)

After the paper is drafted and patched, suggest the user open the vault:

```bash
open -a Obsidian <wiki>
```

Walk them through the Obsidian one-time setup if not already done.

### Optional: render as a polished static site

If the user wants to see what the shareable subset looks like as a published document — useful for client-facing delivery or internal reviews — offer the **MkDocs Material** render target documented in `publish.md` (§"Optional: Render as a polished static site (MkDocs Material)"). The Skill ships an Anthropic-inspired theme in `templates/mkdocs-material/` that landed during the wiki-experiment-vanna run (2026-04-11).

The shape of the offer: *"Want me to render this as a beautiful static site? It takes ~90 seconds and runs locally on `http://127.0.0.1:8000/`. I'll use the MkDocs Material template with the Anthropic theme."*

Do NOT invoke this unprompted — it requires `pip install` into a venv and the user may prefer to stay in Obsidian. Wait for an explicit ask. When invoked, follow the steps in `publish.md` exactly.

## Step 8 — Self-check

Before declaring the run done, verify:

- [ ] `<wiki>/CLAUDE.md`, `index.md`, `log.md` exist
- [ ] `<wiki>/papers/<cluster-slug>/` has at least 6 numbered section files
- [ ] Each section has valid frontmatter (`paper`, `section`, `order`, `audience`, `status`, `last_updated`)
- [ ] `findings.md` (or `05-findings.md`) has at least one citation to a `raw/` file
- [ ] `methodology.md` is reproducible (parameters, tools, decisions stated)
- [ ] `discussion.md` has at least one `### ... [INTERNAL]` subsection
- [ ] `references.md` lists every `raw/` file cited
- [ ] `index.md` shows the paper (Dataview query renders correctly when opened in Obsidian)
- [ ] `log.md` has the Tranche 1 entry
- [ ] git has at least 2 commits (scaffold + Tranche 1)
- [ ] Run the publish verb (see `publish.md`) and verify `<wiki>/share/<cluster-slug>.md` exists

If anything fails, fix it before declaring done.

## Step 9 — Iterate the Skill (only if user requests)

Ask the user: "Anything about this run that felt awkward? If so, I can patch the Skill files at `~/.claude/skills/build-llm-wiki/` so the next invocation doesn't have the same problem."

This is the **only** time this Skill modifies its own files. The Skill grows wiser by being used.

---

## Conventions

- **One paper per cluster** by default. Split into two papers only if a cluster exceeds 200K raw tokens or (per `granularity.md` profile) the paper_type's split threshold.
- **Sections are numbered** (`00-abstract.md`, `01-introduction.md`, ...). Lexicographic order = paper order.
- **Frontmatter is required** on every section file. Use the templates in `templates/paper/`.
- **`paper_type` declared in `00-abstract.md`** (values: `consulting` | `code-archaeology` | `tutorial`) selects the granularity profile (word targets, split threshold) and the publish-header template. Defaults to `consulting` if omitted. See `granularity.md` and `publish.md`.
- **Citations live in the References section**. Inline claims link to `[[08-references#F1]]`.
- **Discussion section is the only place** that contains explicit interpretation/judgment. Findings is evidence-only.
- **`[INTERNAL]` markers** are heading suffixes (`### Yogesh's read [INTERNAL]`). The publish verb strips them.
- **Granularity is discovered, not planned**. Always do a Survey substep before drafting.
- **Per-section commits** during drafting — keeps git history clean and obsidian-git happy.

---

## Pointers

- Plan that birthed this Skill: `~/.claude/plans/glistening-tumbling-sutherland.md`
- Karpathy's gist: https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
- Obsidian: https://obsidian.md
- Minimal theme (for Obsidian): https://github.com/kepano/obsidian-minimal
- MkDocs Material (the canonical render target for `share/`): https://squidfunk.github.io/mkdocs-material/
- Anthropic theme template: `~/.claude/skills/build-llm-wiki/templates/mkdocs-material/`
- Experiment that birthed the render target + theme: `~/CodeWorks/wiki-experiment-vanna/POSTMORTEM.md`
