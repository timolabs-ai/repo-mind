# Per-tranche workflow

A **tranche** is one ingest cycle: surveying a cluster, drafting one paper, interviewing the user, patching, updating navigation, and stress-testing. One tranche per session is the default cadence.

The workflow has **7 substeps**. They are sequential. Do not skip the Survey or Confirm steps — they are how we avoid wasting effort drafting the wrong shape.

---

## 1. Survey

**Goal**: Understand what's in the cluster *before* committing to a paper outline.

### 1a. Domain prime (before anything else)

Before globbing code, read the *project's* top-level orientation material. This gives Survey a vocabulary for the codebase's domain so cluster proposals are grounded in what the project says it is, not what the agent guesses from filenames.

Actions:
- Read `README.md`, `ARCHITECTURE.md`, and any `docs/*.md` at top level. Skim only; no full-read.
- Extract the 3-5 most frequently repeated domain nouns (e.g. for Keycloak: "SPI", "provider", "realm", "Quarkus", "adapter").
- Write a one-paragraph domain hint to `<wiki>/memory/domain-prime.md` with frontmatter `type: project`. Cite the source docs.
- **This hint is then prepended to every cluster-proposal and Draft prompt** for the rest of the tranche.

If no README or ARCHITECTURE exists: say so explicitly in `memory/domain-prime.md` and proceed — the absence is itself a signal (factory-delta candidate: "codebase has no README; confirmed with user").

### 1b. Rationale-grep (before globbing for cluster files)

Extract the rationale the team has already written — in code comments — before any analysis begins. This often contains decade-old knowledge that nobody has written down elsewhere.

Actions:
- Run a rationale-grep across the codebase (or at least the cluster scope if it's tightly bounded):
  ```bash
  grep -rn --include='*.java' --include='*.py' --include='*.js' --include='*.ts' \
    --include='*.go' --include='*.rs' --include='*.rb' --include='*.kt' \
    -E '(# |// |/\* *|\* *)(WHY|NOTE|HACK|TODO|XXX|FIXME|HISTORY): *' <cluster-root>
  ```
- Select the **top 10-20 most substantive hits** — skip trivial TODOs like `# TODO: rename variable`, keep meaty ones like `# WHY: we can't use ServiceLoader here because OSGi`.
- Pre-populate `papers/<cluster>/02-background.md` §2.4 with the chosen hits as `file.ext:LINE` citations.
- If 0 substantive hits: record "no surviving rationale comments in the cluster" in §2.4 — this itself is a finding worth flagging.

### 1c. Cluster selection (the original Survey — globs files, picks themes)

Actions:
- Glob the source files for this cluster.

### Paper-naming convention — use architectural motifs

**Name papers for the architectural phenomenon surfaced, not the code location.** The paper is *about* the pattern, not *about* the folder.

Good paper slugs:
- `auth-chain` — a linear flow (login → session → refresh → logout)
- `crypto-perimeter` — a boundary / trust-zone (everywhere encryption enters + exits)
- `domain-entity-fleet` — a copy-paste multiple (N entities sharing a broken pattern)
- `god-service-fleet` — oversized classes exceeding a convention
- `module-wiring` — DI topology / module dependency structure
- `transaction-boundary` — cross-cutting concern interface
- `multi-tenancy-perimeter` — the tenant-scoping surface

Bad paper slugs (avoid):
- `user-service` — names a folder, not a phenomenon
- `billing-module` — names code location
- `api-layer` — names an architectural layer without identifying what's notable about it

Common motif vocabulary to reach for during Survey:

| Suffix | Use for |
|---|---|
| `-chain` | Linear flow through N stages (auth-chain, save-chain, validation-chain) |
| `-perimeter` | Boundary where a concern enters + exits (crypto-perimeter, multi-tenancy-perimeter) |
| `-fleet` | Copy-paste multiples with drift (entity-fleet, service-fleet, config-fleet) |
| `-wiring` | Module / DI / registration topology (module-wiring, service-wiring) |
| `-boundary` | Cross-cutting interface (transaction-boundary, async-boundary) |
| `-pipeline` | Multi-stage async/batch processing (ingest-pipeline, report-pipeline) |

Why this matters: a reader opening `papers/auth-chain/` knows they're reading about *the chain*, not "everything in the auth module". Papers named by motif are also easier to synthesize across (SYNTHESIS.md) because the motif names name the cross-cutting pattern directly.

If the cluster doesn't match any of these motifs, name it for what it actually is — but still avoid folder names. `controller-return-type-drift`, `hibernate-filter-omissions`, `threadlocal-leak-surface` are all fine.

- For each candidate file:
  - If `.md`: Read the first ~50 lines and the headings (`grep "^#"`). Note the size in tokens (rough estimate: 1 word ≈ 1.3 tokens).
  - If `.pptx.txt` or `.txt`: Read the first ~50 lines.
  - If `.json`: Read structure only (`jq keys` or first 30 lines).
  - **Do NOT read full files at this stage.** That's drafting, not surveying.
- Identify themes: what is this cluster *about*?
- Identify gaps: what's missing that the user might fill in the interview?
- Flag sensitive content.

### Parallel Check 2 (when Survey produces 3+ candidates)

When the Survey surfaces multiple candidate clusters, run Check 2 on all of them **simultaneously** rather than sequentially. This collapses weak candidates and confirms the strongest in one round, saving a full round-trip per rejected candidate. Learned from a past Java engagement, Tranche 3: three candidates evaluated in parallel, two collapsed (RED + YELLOW), one confirmed (GREEN with 93% overlap signal).

### Diff-based Check 2 (for clusters without a base class)

Not all clusters have a single base class for JavaLens `get_type_hierarchy`. Fleet patterns (microservice copy-paste, configuration drift, template divergence) have no inheritance hierarchy — the signal is **quantified structural overlap** instead: how many files are identical or near-identical across instances? If >5 duplicates with measurable drift, the cluster is GREEN. Learned from a past Java engagement, Tranche 3: the copy-paste fleet had no base class, but 93% automailer overlap + 18 QueryService copies + 4 drift variants = strong GREEN signal.

The POSTMORTEM lesson generalizes: *"Check 2 = pick the pattern with the strongest quantified signal"* — type hierarchy is one signal, structural overlap is another, dependency count is a third (past Java engagement T5: AppConfig with 584 dependents).

**Output**: A proposed paper outline as a markdown list. Example:

```
## Proposed paper: papers/ticket-intelligence/

00-abstract.md          → Synthesized last (after other sections)
01-introduction.md      → From CLAUDE.md + execution_plan.md headings
02-background.md        → Freshservice context (gap; will need interview)
03-methodology.md       → From BERTopic .py code + topic_config.json
04-data.md              → From .py code + parquet column metadata
05-findings.md          → From findings_report.md + topic_summary.json
06-discussion.md        → Mostly interview-driven (gap)
07-recommendations.md   → From execution_plan.md + action_items_checklist.md
08-references.md        → All cited raw/ files
09-appendix.md          → SKIP for v1
```

For each section, write **one line** explaining what raw material maps to it and any gap that needs interview content. Mark sections to skip explicitly.

## 2. Confirm

Show the proposed outline to the user via AskUserQuestion or chat. Ask:

> "Here's the proposed paper outline. Should I draft it as-is, or do you want to merge/split/skip/add sections?"

The user may:
- Approve as-is → proceed
- Edit (e.g., "skip background, expand findings into 5a/5b/5c")
- Reject → revise the outline based on their feedback and re-confirm

**Do not draft until the outline is confirmed.** This is the gate.

## 3. Draft

Now read the relevant raw files **in full** and write each section.

### Bash `cd` warning — use `git -C` for sibling repos

**Never use `cd <dir> && git ...`** in a session. Bash `cd` persists the working directory across tool calls, and subsequent Grep/Glob calls will silently search the wrong directory. Use `git -C <dir> ...` instead — it runs the git command in the specified directory without changing cwd. This was learned the hard way in a past Java engagement, Tranche 1 (POSTMORTEM §2 D7, ~10 min of confused debugging).

### Reading big files (>500 LOC)

For source files over ~500 lines, prefer **JavaLens `analyze_type`** (if available) over chunked `Read`. `analyze_type` returns the class structure (methods, fields, annotations, inheritance) without hitting the Read tool's token limit — typically in one call. Only fall back to `Read` with offset/limit when you need the actual code body for an evidence paragraph.

For files over ~800 lines, a naive `Read file.py` hits the 10K-token Read tool limit and wastes tool calls. Use a structure-first approach instead:

- **Python / generic source**: grep the class/method skeleton first — `grep -n '^\(class\|def\|async def\)' file.py` — then `Read` targeted line ranges for the specific methods you need evidence from.
- **Java** (a past Java engagement and any future Java engagement): **prefer JavaLens MCP over grep.** `javalens.outline(file=...)` returns the class structure with compiler accuracy (inheritance, overloaded methods, visibility, annotations). `javalens.find_references(symbol=...)` and `javalens.call_hierarchy(symbol=...)` answer "who calls this" and "what does this call" questions that grep cannot. `javalens.type_hierarchy(class=...)` enumerates subclasses and implementers. Only `Read` a Java file in full when you need evidence paragraphs quoting specific surrounding context.
- **Any language, any file >2000 LOC**: don't try to hold it whole. Plan your Findings first, then read only the line ranges each Finding's evidence paragraph actually needs.

This substep was added after the vanna run had to re-read `agent.py` (1,407 LOC) in four chunks because the first attempt exceeded the Read limit. See `~/CodeWorks/wiki-experiment-vanna/POSTMORTEM.md` delta #2.

**Order of drafting**:
1. References (08) — start here so you know what you're citing
2. Methodology (03), Data (04) — the factual scaffolding
3. Background (02), Introduction (01) — context
4. Findings (05) — the evidence (heaviest section)
5. Recommendations (07) — what to do
6. Discussion (06) — the interpretation layer (often partially filled, rest comes from interview)
7. Abstract (00) — written *last*, summarizing everything else

For each section:
- Use the matching template from `~/.claude/skills/build-llm-wiki/templates/paper/`
- Fill in the frontmatter (`paper`, `section`, `order`, `audience`, `status: draft`, `last_updated`)
- Write 200–800 words of substantive content
- Cite sources via `[[08-references#F1]]` style links
- For `06-discussion.md`: add explicit `### Yogesh's read [INTERNAL]` placeholder subsections to fill in during the interview

### Confidence tiers on every Finding

For `05-findings.md` specifically: every Finding **must** include a `**Confidence**: EXTRACTED | INFERRED | AMBIGUOUS · **Score**: 0.XX` line between Evidence and Source.

- **EXTRACTED** (0.95–1.00) — literal, reproducible observation. Any reviewer can re-run the grep or open the file at the cited LINE and see the finding. No interpretation between code and claim.
- **INFERRED** (0.60–0.90) — cross-references 2+ sources OR connects code structure to design intent. Reasonable, but another reviewer could disagree on framing. Use the lower end (0.60-0.75) when the inference chain is long.
- **AMBIGUOUS** (0.10–0.30) — the author is uncertain; flagged for Interview or deferred to Discussion. An AMBIGUOUS finding must either become EXTRACTED/INFERRED after Patch, or be moved out of Findings (to Discussion as a hypothesis).

After Draft, run `python3 ~/.claude/skills/build-llm-wiki/lint/lint-findings.py papers/<cluster>/05-findings.md`. Warning W5 fires if any Finding lacks a confidence tier. Fix before proceeding to Interview.

**Commit each section as it's drafted** — clean git history, easy rollback.

### Draft also emits `ai_knowledge_base/` — the machine-readable layer

Papers are the *prose* view of a cluster. The parallel `ai_knowledge_base/` is the *structured* view that an agent queries during future sessions — same facts, different shape, optimized for token-efficient lookups.

On first-ever tranche against a codebase, scaffold `ai_knowledge_base/` by copying the template:

```bash
cp -R ~/.claude/skills/build-llm-wiki/templates/ai_knowledge_base/. <wiki>/ai_knowledge_base/
```

Then during Draft, the agent fills in (or extends):

- **`registry/endpoints.json`** — every HTTP/API handler the paper's cluster touches. Structured record per plan in `templates/ai_knowledge_base/SCHEMA.md`.
- **`registry/entities.json`** — every data entity in scope.
- **`registry/services.json`** — every service + its dependencies + methods, with `file:LINE` for each.
- **`registry/queries.json`** — every named query (SQL / ORM / GraphQL) in scope.
- **`registry/config-map.json`** — config keys consumed by the cluster's code.
- **`graphs/module-dependencies.json`**, **`service-call-graph.json`**, **`entity-relationships.json`** — graph JSON with `nodes` + `edges` arrays per the SCHEMA.
- **One `graphs/<cross-cut>-flow.json`** for any cross-cutting concern the paper surfaces (e.g. `auth-context-flow.json`, `transaction-flow.json`). Template: `graphs/cross-cut-flow.json`.
- **`patterns/<name>.md`** for any canonical code pattern the cluster establishes.
- **`traces/<scenario>.md`** for each end-to-end flow the paper walks.
- **`annotations/business-rules.md`**, **`gotchas.md`**, **`decisions.md`** — append new entries as the paper surfaces them.
- **`index.json`** — update to list any new trace and pattern files.

Keep the registry + graph shape consistent across engagements — the MCP server (`ai_knowledge_base/scripts/kb-mcp-server.py`) depends on the SCHEMA and will fail on drift.

Why the parallel layer:
- Papers are read by humans once; the KB is queried by agents every session.
- Citations in papers link to registry records (`[[../../ai_knowledge_base/registry/services.json#ServiceName]]`), so one source of truth holds the LOC counts, file paths, dependency lists.
- The `scripts/generate-registry.sh` + `generate-graphs.sh` tooling keeps registry and graphs fresh *between* tranches — the factory doesn't need to regenerate everything at each run.

If a stack-pack exists for the codebase (`~/.claude/skills/onboard-codebase/stack-packs/<stack>/`), it ships an `extract-registry.sh` hook that `generate-registry.sh` calls. For stacks without a pack, Draft writes the JSON by hand based on the files it reads — slower but identical output shape.

## 4. Interview

Ask the user 3–5 targeted questions designed to fill the gaps you identified during Survey + Draft.

Question patterns:
- **Methodology gaps**: "I see BERTopic v3 was used but I couldn't find the topic count or embedding model. What were they?"
- **Discussion / judgment**: "What's the consultant read on Finding 1? Is it the wedge for the FY27 plan or just one of many?"
- **Stakeholder context**: "Who's the audience for this paper? Who pushed back, and on what?"
- **Recommendation owners**: "Who owns the action items in section 07? What's the timeline?"
- **What was rejected**: "Anything you considered including but cut? Why?"

Use AskUserQuestion if the answers can be multiple choice. Use chat for open-ended judgment questions.

## 5. Patch

Update sections with interview content:
- `06-discussion.md` — fill the `[INTERNAL]` subsections with the user's quoted judgment
- `03-methodology.md`, `04-data.md` — fill any gaps identified
- `07-recommendations.md` — add owners, timelines from interview
- `00-abstract.md` — write *now*, after everything else has stabilized

For each patched section, update `status: draft` → `status: reviewed` and `last_updated`.

Commit the patches.

## 6. Update navigation

- Open `<wiki>/index.md` and verify the Dataview query shows the new paper. (It should automatically — but check that the paper's `00-abstract.md` has correct frontmatter.)
- Append a Tranche entry to `<wiki>/log.md`:

```markdown
## YYYY-MM-DD — Tranche N: <Cluster Name>
- Paper: papers/<cluster-slug>/
- Sections drafted: 00, 01, 02, 03, 04, 05, 06, 07, 08
- Sections skipped: 09 (no appendix material this round)
- Sources cited (in raw/): N files
- Interview questions: N
- Drafted by: Claude (Skill build-llm-wiki)
```

### 6a. Extend GUIDED-TOUR.md

The factory maintains a top-level `<wiki>/GUIDED-TOUR.md` — the first file a new reader opens. On every tranche:

- **First tranche:** copy `~/.claude/skills/build-llm-wiki/templates/GUIDED-TOUR.md` into `<wiki>/GUIDED-TOUR.md` and fill in the top-level metrics + the first tranche's subsection.
- **Subsequent tranches:** append a new `## Tranche <N> — <paper-title>` block following the template shape (headline findings, wiki-links, ticket range). Update the engagement metrics table.

The operator may hand-edit the tour between tranches; preserve their edits and only rewrite the template-structured sections.

### 6b. Regenerate KB-MAP.canvas

Run `python3 ~/.claude/skills/build-llm-wiki/templates/scripts/regenerate-kb-map.py <wiki>` (or the copy installed at `<wiki>/scripts/regenerate-kb-map.py`). This reads `<wiki>/papers/` and rewrites `<wiki>/KB-MAP.canvas` with one ring-laid-out card per paper plus a central hub. Idempotent — safe to call anytime.

The Canvas is a visual wall-chart consumed by humans opening Obsidian; it's the stakeholder-ready single-view of the engagement.

Commit the updated GUIDED-TOUR.md + KB-MAP.canvas alongside the paper section files.

## 7. Stress test

**Default: user-posed questions.** Ask the user to pose **3 questions** of the wiki that the paper should be able to answer. User-posed questions catch blind spots the author misses.

**If the user approves proceeding without pause**: self-test is acceptable but must be flagged in the log entry as "stress test 3/3 (self-test)" so future sessions know it wasn't user-validated. Learned from past Java engagement T2+T3: the user approved proceeding, self-test passed, but POSTMORTEM §2 flagged it as friction both times.

For each question:
- Read **only** the paper sections (not raw/) to compose the answer.
- Cite at least one section in the answer.
- The answer should be specific, not vague.

The user judges each answer correct/incorrect/useful. If any fail:
- If it's a content gap → patch the relevant section
- If it's a structure gap → consider whether the section template needs improvement (potential Skill iteration)

If all 3 pass, **declare Tranche N done**. Otherwise iterate.

### 7b. Synthesis prompt (fires only when Tranche ≥ 3)

After the third (and every subsequent) tranche completes, prompt the user to draft or refresh `<wiki>/SYNTHESIS.md`:

> "You've shipped {{N}} papers. Cross-paper synthesis has signal now — want me to draft SYNTHESIS.md? It walks the emergent patterns across all {{N}} papers, names where the three layers (docs / papers / tickets) agree vs. diverge, and produces a prioritized fix-first queue. ~20 minutes of agent time + 10 minutes of human review."

If they approve:
- Copy `~/.claude/skills/build-llm-wiki/templates/SYNTHESIS.md` to `<wiki>/SYNTHESIS.md` (first-ever synthesis only — existing content preserved).
- Read every paper's `00-abstract.md` + `05-findings.md` + `07-recommendations.md` to populate:
  - The engagement metrics table (per-paper row)
  - Cross-paper pattern section (the emergent findings that no single paper captures)
  - Consensus surface (where docs + papers + tickets agree — highest-confidence items)
  - Divergence surface (where they disagree — follow-up candidates)
  - Fix-first prioritization queue
- Ask the user 2-3 open questions: *"What's the single most worrying pattern across the papers?"* / *"Are there concerns from any layer that haven't shown up in tickets yet?"* — their answers go into the Divergence section.
- Commit the result.

If they decline: note it in the log and proceed. Future tranches re-prompt.

With < 3 papers: skip this step silently (no synthesis signal yet).

### 7a. Cost report — append to POSTMORTEM.md

Before declaring the tranche done, append a **Cost (this tranche)** block to `<wiki>/POSTMORTEM.md` with concrete measurements. This anchors the compounding claim (T1 → T5 trend) in real numbers.

Template:

```markdown
## Cost (Tranche N)

- **Wall-clock**: X min (from Survey start to Stress-test pass)
- **Agent turns**: N (count of assistant responses this session)
- **Subagent count**: Z (parallel Explore/Plan agents spawned)
- **Input tokens (approx)**: ~X (from session transcript, if visible)
- **Output tokens (approx)**: ~Y
- **Files read**: N
- **Files cited in paper**: M
- **Tokens per finding**: (input+output) / findings = Y
- **Human time in Confirm + Interview gates**: M min
- **False starts**: K (clusters proposed then rejected in Confirm)
```

Missing fields are allowed (not every runtime exposes token counts). For the ones the runtime DOES expose, fill them in. For the rest, the operator fills them during the POSTMORTEM review — the template is there to prompt the question.

**Why this matters**: the compounding claim (tranche time and bulk trend down across runs while analytical density holds) is only believable if measured. POSTMORTEM cost blocks accumulate into a graph across tranches — that graph is the real evidence for `ROADMAP.md`'s month-3 benchmark milestone.

---

## After the tranche

If the user wants to continue with another tranche in the same session, return to Step 1 (Survey) for the next cluster. Otherwise stop here — future sessions can resume by reading `index.md` and `log.md`.
