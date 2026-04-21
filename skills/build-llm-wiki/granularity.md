# Granularity rules

## Paper types (profiles)

Each paper declares a `paper_type` in its `00-abstract.md` frontmatter. The type drives word-count targets, split thresholds, default Recommendations framing, and publish header style.

| `paper_type` | Source kind | Word target | Rich | Split threshold | Recommendations default | Publish header |
|---|---|---|---|---|---|---|
| `consulting` *(default)* | Narrative: meeting transcripts, strategy decks, analysis outputs. Low citation density. | 3K–5K | 5K | >8K | Owner / Timeline / Effort / Dependencies | CONFIDENTIAL banner + reviewer line |
| `code-archaeology` | Source code read at write-time. File:line citations dense. Long evidence paragraphs. | 5K–12K | 12K | >15K | OSS Applicability / Preconditions / Effort (overridable to consulting framing for paying engagements) | Provenance line naming the source paper — no CONFIDENTIAL theater |
| `tutorial` | Step-by-step procedure. Optimized for copy-paste. | 1K–2K | 2K | — | Not applicable | Title + date only |

**Common overrides**:

- A `code-archaeology` paper for a **paying consulting engagement** (e.g. a paid engagement) keeps the 5K–12K word target AND the code-archaeology publish header style, but switches to the **consulting Recommendations framing** (Owner / Timeline / Effort / Dependencies) because there's a real client who will act on the recommendations. Document the override in `06-discussion.md` under a framing-choice subsection.
- A `consulting` paper with unusually dense citation material can use the code-archaeology word range without changing `paper_type`. Note in Discussion.

The `paper_type` field was added after the `wiki-experiment-vanna` run surfaced that the original 3K–5K target forced a 10K code-archaeology paper to flag as "split" when it was correctly sized for its type. See `~/CodeWorks/wiki-experiment-vanna/POSTMORTEM.md` delta #1.

## Per-tranche bounds

```
raw input          ≤ 200K tokens   (leaves room for drafting + interview in 1M context)
papers produced    1 (sometimes 2 if cluster is exceptionally rich)
sections per paper 6–10 (canonical set; some optional like Appendix)
words per section  200–800
total per paper    ~2K–8K words
compression        5×–50× from raw input
```

## Stop criterion

A paper is "done" when **either**:

1. All canonical sections (00–08) are drafted, **OR**
2. **The irreducible set is complete**: Findings + Methodology + Recommendations.

The Abstract is always written last and is required.

The Appendix (09) is optional and usually skipped on first pass.

## Section size guidance

| Section | Typical words | Notes |
|---|---|---|
| 00-abstract | 200–250 | Hard cap. The TL;DR. Written last. |
| 01-introduction | 200–400 | Problem, scope, claims |
| 02-background | 200–500 | Prior context, no opinions |
| 03-methodology | 300–800 | Reproducibility = the longest section often |
| 04-data | 200–500 | What was measured |
| 05-findings | 400–800 | Evidence section, often the longest |
| 06-discussion | 300–600 | Interpretation + judgment |
| 07-recommendations | 200–500 | Actions, owners, timelines |
| 08-references | 100–300 | One entry per cited source |
| 09-appendix | 0–500 | Usually skipped |

**Total target**: ~3000–5000 words for a typical paper. ~5K is a "rich" paper. >8K → split into 2 papers.

## When to split a cluster into multiple papers

Split if **any** of these are true:

- Raw input exceeds 200K tokens
- A single Findings section would have >10 distinct findings
- The cluster covers two genuinely independent workstreams (e.g., "an architecture paper" might split into "Multi-tenant Architecture" + "Business Logic")
- The user explicitly says so

When splitting, name the papers descriptively:
- `papers/ticket-intelligence-methodology/`
- `papers/ticket-intelligence-findings/`

NOT:
- `papers/ticket-intelligence-1/`
- `papers/ticket-intelligence-2/`

## What discovery means

**Granularity is discovered during the Survey substep, never pre-committed.**

This is the most important rule. Pre-committing to "5 articles" before reading the cluster leads to:
- Forcing content into the wrong shape
- Missing natural section breaks
- Producing under- or over-curated papers

The Survey takes ~20 minutes and produces an outline. The user ratifies it. Only then do we draft.

If during drafting you realize the Survey was wrong (e.g., a section is empty because there's no source material), STOP and re-confirm with the user. Don't fabricate content.

## Compression ratio sanity check

After drafting, verify:

```
output_words / input_tokens ≈ 1/10 to 1/50
```

- If compression is **<5×** (e.g., 100K input → 20K output): you're copying, not synthesizing. Cut.
- If compression is **>50×** (e.g., 100K input → 1K output): you're losing too much. Expand.

Ratios outside this range usually indicate the cluster size is wrong, not the section count.
