# Publish verb

The publish verb assembles per-section files into a **single polished document per paper** for client delivery, with internal sections stripped.

## When to invoke

The user runs the publish verb manually:
- "Publish the Ticket Intelligence paper"
- "Publish the wiki"
- "Run publish"

The Skill (or any future Claude session) reads this file and executes the steps below.

## Inputs

- The wiki root (e.g., `<target>/kaparthy/`)
- Optionally a specific paper slug; otherwise publish all papers

## Filtering rules

For each paper folder under `papers/`:

1. **Read all section files** in numerical order (00-abstract.md → 09-appendix.md).
2. **Read each section's frontmatter** to determine `audience`.
3. **Decision per section**:
   - `audience: client` → include as-is
   - `audience: both` → include, but strip subsections marked `[INTERNAL]`
   - `audience: internal` → skip the entire section
4. **Subsection stripping** (for `both` sections):
   - Find any heading line ending in `[INTERNAL]` (any heading level: `##`, `###`, `####`)
   - Remove that heading line and all content until the next heading at the **same or shallower** level
   - Example: `### Yogesh's read [INTERNAL]` is stripped along with everything until the next `###` or `##`

## Assembly rules

After filtering, assemble the included sections into one document:

1. Drop the per-section frontmatter
2. Concatenate sections in numerical order
3. Prepend a paper-level header. The template depends on the paper's `paper_type` frontmatter (see `granularity.md` for the profiles):

   **`paper_type: consulting`** *(default)* — client-facing deliverable with a CONFIDENTIAL banner and reviewer line:
   ```markdown
   > **CONFIDENTIAL** — consulting engagement deliverable. Distribution limited to <client> and named reviewers.
   > Reviewer: <consultant name> · Generated: YYYY-MM-DD

   # <Paper title from 00-abstract frontmatter or H1>

   ---
   ```

   **`paper_type: code-archaeology`** — a provenance line naming the source paper and what was filtered. No CONFIDENTIAL theater; code archaeology (especially OSS studies) doesn't need it and confidentiality-banner-on-public-repo reads as fake:
   ```markdown
   > *Source paper: `papers/<paper-slug>/`. Published: YYYY-MM-DD. Sections with `audience: internal` filtered out; `[INTERNAL]` subsections stripped. For the unfiltered version, see the source paper folder.*

   # <Paper title>

   ---
   ```

   **`paper_type: tutorial`** — title and date only:
   ```markdown
   # <Paper title>

   *Published: YYYY-MM-DD*

   ---
   ```

   If `paper_type` is missing or unknown, default to the `consulting` template (safer to over-banner than to under-banner). The `paper_type` → header-template mapping was added after the `wiki-experiment-vanna` run, where the worker session had to invent the code-archaeology provenance line on the spot because the Skill didn't document it. See POSTMORTEM delta #8.

4. Add section dividers (`---`) between sections
5. Save to `<wiki>/share/<paper-slug>.md`

## Output structure

```
<wiki>/share/
├── index.md                    ← lists all published papers
├── ticket-intelligence.md      ← assembled document
├── sample-architecture.md         ← (when other papers exist)
└── ...
```

The `share/index.md` template:

```markdown
# Published Papers

*Generated: YYYY-MM-DD*

| Paper | Last updated | Sections |
|---|---|---|
| [Ticket Intelligence](ticket-intelligence.md) | YYYY-MM-DD | 8 |
| ... | ... | ... |
```

## Steps to execute

1. `mkdir -p <wiki>/share && rm -f <wiki>/share/*.md` (clean rebuild)
2. For each paper folder under `<wiki>/papers/`:
   - Glob section files
   - Read each, filter per audience rules, strip `[INTERNAL]` subsections
   - Assemble into `<wiki>/share/<paper-slug>.md`
3. Generate `<wiki>/share/index.md`
4. Print summary:
   ```
   Published N papers:
     - ticket-intelligence: 7 sections included, 2 skipped (internal), 3 [INTERNAL] subsections stripped
     - sample-architecture:    8 sections included, 1 skipped, 0 stripped
   Output: <wiki>/share/
   ```

## Optional: Render as a polished static site (MkDocs Material)

Produces a beautiful, searchable, Anthropic-themed local documentation site from the `share/` output. Useful when the user wants to see what the "shareable version" actually looks like — the visual gap between plain markdown in Obsidian and a polished published artifact is dramatic, and useful for client-facing delivery or internal reviews.

This step uses **MkDocs Material** with an Anthropic-inspired theme that ships in this Skill's templates (`templates/mkdocs-material/`). The theme landed during the wiki-experiment-vanna run (2026-04-11) and is the canonical publish target.

### When to invoke

The user asks for one of:
- "Render the wiki as a static site"
- "Run publish with render"
- "Show me what this looks like as a site"
- "mkdocs" / "mkdocs material"
- "Build the static site"

Do NOT invoke unprompted after running the regular publish verb — it's a user-facing operation with real tool installs, not part of the default workflow.

### Prerequisites

- **Python 3.10+** (`python3 --version`). If missing, stop and ask the user whether to `brew install python@3.12` or install manually.
- **The `share/` folder already populated.** If not, run the regular publish verb (steps 1–4 above) first.
- **Network access** for `pip install` on first run.

### Hard constraints

1. **Local only by default.** Do NOT deploy, push, or upload anywhere unless the user explicitly asks. `mkdocs serve` runs on `127.0.0.1`, and `mkdocs build` produces local files at `<sibling>/site/site/`.
2. **Sibling, not nested.** The `site/` folder lives as a sibling of the wiki, not inside it. This keeps the wiki's git repo and Obsidian vault untouched by render-related noise (`venv/`, `site/` build output, `__pycache__/`).
3. **Use a Python venv.** Do NOT pip install globally. The venv lives inside `<sibling>/site/venv/`.
4. **No background processes left running.** Start `mkdocs serve` in the foreground (or backgrounded with an explicit log file) and tell the user they'll Ctrl+C it when done.
5. **Do NOT touch the source wiki.** `papers/`, `raw/`, `CLAUDE.md`, `index.md`, `log.md` are off-limits. This step is render-only.

### Steps

1. **Create a sibling site directory.** If the wiki lives at `<parent>/<wiki>/`, create `<parent>/site/`:

   ```bash
   mkdir -p <parent>/site
   cd <parent>/site
   ```

2. **Set up venv and install pinned dependencies** from the Skill's requirements template:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install -r ~/.claude/skills/build-llm-wiki/templates/mkdocs-material/requirements.txt
   ```

   The template pins `mkdocs==1.6.1`, `mkdocs-material==9.7.6`, `pymdown-extensions==10.21.2` — the versions the Anthropic extra.css was validated against. Updating intentionally is fine, but unpinned `pip install mkdocs-material` may pull a newer version whose CSS variable names diverge.

3. **Copy the Skill template** (Anthropic theme + config) into `site/`:

   ```bash
   cp -R ~/.claude/skills/build-llm-wiki/templates/mkdocs-material/mkdocs.yml ./mkdocs.yml
   mkdir -p docs/stylesheets
   cp ~/.claude/skills/build-llm-wiki/templates/mkdocs-material/docs/stylesheets/extra.css docs/stylesheets/extra.css
   ```

4. **Copy the published content** from the wiki's `share/` into `docs/`:

   ```bash
   cp <parent>/<wiki>/share/index.md docs/index.md
   cp <parent>/<wiki>/share/*.md docs/
   # If a POSTMORTEM.md exists at the experiment parent level, include it too:
   if [ -f <parent>/POSTMORTEM.md ]; then
     cp <parent>/POSTMORTEM.md docs/postmortem.md
   fi
   ```

5. **Edit `mkdocs.yml`** (the three placeholder lines marked `# ← Set to...` at the top, plus the `nav:` block at the bottom):

   - `site_name:` — the wiki or paper title
   - `site_description:` — one-line description
   - `nav:` — list each page under `docs/` in reading order. Example for a single-paper wiki:

     ```yaml
     nav:
       - Home: index.md
       - <Paper Title>: <paper-slug>.md
       - How This Was Built: postmortem.md   # if postmortem.md exists
     ```

   Everything else in `mkdocs.yml` should stay as-is — the theme config, features, markdown extensions, and `extra_css` pointer are all load-bearing for the Anthropic theme.

6. **Sanity check for Obsidian wikilinks** that the publish verb may have missed:

   ```bash
   grep -rn '\[\[' docs/ || echo "no wikilinks found"
   ```

   The publish verb (steps 1–4 above) normally produces wikilink-clean output. If any `[[...]]` wikilinks remain **that are not inside backticked code spans** (i.e., not rendered as inline code), they need conversion. A one-shot Python script for common patterns:

   ```python
   import re, pathlib
   for p in pathlib.Path("docs").rglob("*.md"):
       text = p.read_text()
       # [[XX-name#anchor]] → markdown anchor link within the same page
       text = re.sub(r'\[\[(\d+-[a-z-]+)#([a-z0-9-]+)\]\]',
                     r'[\1#\2](#\2)', text)
       # [[XX-name]] → plain link to a slug on the same page (best-effort)
       text = re.sub(r'\[\[(\d+-[a-z-]+)\]\]',
                     lambda m: f'[{m.group(1)}](#{m.group(1)})', text)
       # [[../../BENCHMARK.md]] and similar relative paths → inline code
       text = re.sub(r'\[\[(\.\./[^\]]+)\]\]', r'`\1`', text)
       p.write_text(text)
   ```

   Wikilinks inside backticked code spans (e.g., `` `[[CLAUDE#curation-rules-for-raw]]` `` where the author is showing a literal broken-link example) render correctly as-is and should NOT be rewritten.

7. **Build and serve**:

   ```bash
   mkdocs serve --dev-addr 127.0.0.1:8000
   ```

   Or for one-shot static output without a running server:

   ```bash
   mkdocs build
   # Output at <parent>/site/site/index.html
   ```

   The first build is typically <1 second for a small paper repository.

8. **Tell the user to open** `http://127.0.0.1:8000/` in a browser. They'll Ctrl+C the serve process when done; the `site/site/` folder remains on disk and can be re-opened via `file://` directly.

### Design notes — what the Anthropic theme actually does

The template ships an editorial, book-like theme rather than a tech-dashboard theme. Key choices:

- **Palette**: kraft cream (`#F5F0E8`) background, warm near-black (`#191917`) text, Anthropic signature coral (`#CC785C`) for links, accents, focus rings, buttons. Dark mode is warm near-black (`#1F1E1C`) with a lighter coral (`#E8936F`).
- **Typography**: **Source Serif 4** for body prose (variable font, optical sizing, Tiempos-like), **Inter** for headings + chrome + nav + tables (tight tracking, ss01/ss02 stylistic sets), **JetBrains Mono** for code (ligatures off so code characters stay distinct).
- **Navigation**: top tabs for top-level pages (`navigation.tabs` + `navigation.tabs.sticky`), right-sidebar TOC that follows scroll with a coral active indicator, prev/next page links at the bottom (`navigation.footer`), back-to-top button (`navigation.top`).
- **Chrome polish**: rounded 8px corners on code/tables/search/admonitions, coral focus rings, hover-revealed permalinks, warm scrollbars, two-tier footer, pill-shaped search with coral focus glow.
- **Layout**: 48rem max content width, centered, generous padding, hairline section separators on H2 headings.

### Customizing the theme

- **Palette**: edit the two `[data-md-color-scheme="..."]` blocks in `docs/stylesheets/extra.css`. All colors are CSS variables; no rebuild needed beyond `mkdocs serve` hot-reload.
- **Typography**: change `font.text` in `mkdocs.yml` (loads via Google Fonts automatically) and update the `.md-typeset` / `.md-typeset h*` rules in `extra.css` to match.
- **Logo**: change `theme.icon.logo` in `mkdocs.yml` — Material supports `material/*`, `octicons/*`, `fontawesome/*`, `simple/*`. Default is `material/telescope`.
- **Nav depth**: for multi-paper wikis, nest the `nav:` tree with section headings (Material renders them as tab dropdowns).

### What this step is NOT

- **Not a deployment pipeline.** `mkdocs gh-deploy` and similar are out of scope unless the user explicitly asks. Default is local-only.
- **Not a replacement for the publish verb.** The regular publish verb produces `share/*.md`; this step renders those into a browsable site. Both are needed for a full render.
- **Not an Obsidian substitute.** Obsidian is still the editing environment; MkDocs Material is the *reading* environment for the shareable subset.

## Edge cases

- **Paper has no `00-abstract.md`**: skip the whole paper and warn the user
- **Section file with malformed frontmatter**: skip that section, warn
- **`audience` not in {client, internal, both}**: default to `internal` (safe), warn
- **`share/` is dirty**: empty it before rebuilding (don't merge with old content)
- **Stripped subsection leaves an empty parent section**: leave the parent heading anyway (visual continuity)

## What this verb is NOT

- Not a transformation engine — it doesn't rewrite content, only filters and assembles
- Not lossy in a way the user can't audit — every dropped section is reported in the summary
- Not destructive — it never modifies `papers/`, only writes to `share/`
