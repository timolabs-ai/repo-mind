# Per-tranche workflow

A **tranche** is one ingest cycle: surveying a cluster, drafting one paper, interviewing the user, patching, updating navigation, and stress-testing. One tranche per session is the default cadence.

The workflow has **7 substeps**. They are sequential. Do not skip the Survey or Confirm steps — they are how we avoid wasting effort drafting the wrong shape.

---

## 1. Survey

**Goal**: Understand what's in the cluster *before* committing to a paper outline.

Actions:
- Glob the source files for this cluster.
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

**Commit each section as it's drafted** — clean git history, easy rollback.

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

Commit.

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

---

## After the tranche

If the user wants to continue with another tranche in the same session, return to Step 1 (Survey) for the next cluster. Otherwise stop here — future sessions can resume by reading `index.md` and `log.md`.
