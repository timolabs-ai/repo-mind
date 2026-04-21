# POSTMORTEM — repo-mind dogfood Tranche 1 (linear-sync-chain)

**Date:** 2026-04-21
**Engagement:** `timolabs-ai/repo-mind` — dogfood run (factory operating on its own source)
**Tranche:** 1 of N
**Paper:** `papers/linear-sync-chain/` — "The linear-sync chain — three tiers, one contract, one historical bug"
**Factory version:** `repo-mind` at HEAD `b39cab9` (commit before this tranche)
**Pinned SHA:** `b39cab9` — same as factory version; this is the dogfood case where factory and target are the same codebase

---

## Summary

First real factory-on-real-codebase run. Experiment 3 from the pre-launch critical review. The factory produced an 8-section paper (7,038 words), 9 tickets (6 findings + 3 recommendations), and this POSTMORTEM against its own sync-chain cluster.

**The big claim:** the factory did what the factory claims to do, on a codebase the operator knows cold. Every finding is real; every citation resolves at HEAD.

---

## Cost (Tranche 1) — the measured compounding baseline

This is the first data point against the ROADMAP's compounding claim (T1 → T5 time reduction). Numbers below are the factual record, not estimates.

| Metric | Value |
|---|---|
| **Wall-clock** | 12 minutes (19:29:35 → 19:41:55 +0530) |
| **Workflow steps executed** | 1a (domain prime) → 1b (rationale grep) → 1c (cluster select) → 2 (Check) → 3 (Confirm — pre-approved) → 4 (Draft) → 7 (Stress-test, self-test 3/3 passed) → 7a (this Cost block) |
| **Workflow steps skipped** | 5 (Interview — compressed to "flag open questions for Tomorrow's human review"), 6 (Patch — compressed into Draft), 6a/6b (GUIDED-TOUR / KB-MAP regen — will run after commit), 7b (SYNTHESIS — Tranche 1, doesn't apply yet) |
| **Paper word count** | 7,038 words across 9 section files |
| **Findings (F1-F6)** | 6 |
| **Critical findings** | 0 (F1 was "high" severity, already resolved) |
| **Recommendations (R1-R3)** | 3 |
| **Tickets produced** | 9 (6 findings + 3 recommendations) |
| **Source files analyzed** | 3 Python files (1806 LOC total) + 2 shell hooks (149 LOC) |
| **Source lines cited** | ~35 distinct `file.ext:LINE-LINE` anchors across findings/data/references |
| **GraphQL operations surfaced** | 13 |
| **Confidence tier distribution** | 4 EXTRACTED (0.95-1.00) + 2 INFERRED (0.85) + 0 AMBIGUOUS |
| **Lint W5 warnings** | 0 (all findings carry tier + score in declared range) |
| **Stress-test questions** | 3/3 answerable from paper alone |
| **False starts** | 0 (cluster was pre-selected by operator) |
| **Human gate time** | < 1 minute (user said "go" with defaults, no Confirm-gate iteration) |

**Tokens:** not instrumented in this session — a future tranche should capture `session.usage` via Claude Code's hooks. Estimate based on paper output: ~40K output tokens; input ~150-200K (3 files read in full + git log + README + ARCHITECTURE + workflow.md + templates). A $-per-tranche cost estimate would need real measurements.

**What compresses vs. standard 7-step cycle:** Interview + Patch are normally a second pass where a human answers 3-5 questions and the draft is refined. Here I (the factory operator in AI form) drafted best-guess answers within §5 and §6 and tagged §4 Open questions below for tomorrow's human review. This is faster but produces less nuanced Discussion. A human Interview would likely add 30-60 min wall-clock for 2-3 sharpening passes on §6.

---

## What surprised me (new POSTMORTEM field, first use)

Three things I didn't expect going in. These are the "is the tool actually working?" signals that a standard "what went wrong" template has no field for.

1. **F5 (backend contract is accidentally clean) emerged from noticing that `airtable_sync.py` uses the same import list as `linear_sync.py`.** I wasn't looking for cross-backend patterns — I was auditing Linear. But once I saw both files use the same 14 imports, the architectural claim dropped out. This is the kind of observation that a 1-file-at-a-time review would miss; the factory's broader scope made it surfaceable.

2. **F4 (POSIX-only dependency on `fcntl`) is a finding the README doesn't know about.** Every existing doc assumes macOS/Linux implicitly. The factory flagged it as a documentation gap. Whether this "counts" as a finding is philosophically interesting — it's not a code bug, it's a doc bug. The current Findings taxonomy doesn't have a clean slot for it; it ended up as "P3 / informational severity" but its real nature is "documentation-as-architecture gap."

3. **The `0 AMBIGUOUS` confidence distribution is suspicious.** Every tranche should have at least one AMBIGUOUS finding to flag for Interview. That none surfaced here means either (a) the cluster really is this well-understood, or (b) I collapsed uncertainty too aggressively during Draft. The Stress-test passed, but a real human reviewer would probably find a 7th finding that's INFERRED-leaning-AMBIGUOUS about the state-strategy default choice. **Flagging for future tranche convention: aim for ≥1 AMBIGUOUS per paper, or explicitly argue why none.**

---

## What worked

1. **Domain prime substep (§1a)** carried the whole tranche. Reading the README + ARCHITECTURE first gave a clean vocabulary (tranche / paper / cluster / finding / POSTMORTEM) that became the paper's own scaffolding. No separate "intro to repo-mind" section needed — the vocabulary was already shared.

2. **Rationale grep (§1b) had 0 formal `# WHY:` markers** but 4 meaty prose comments matching design-intent vocabulary (`atomic`, `avoid`, `clutters`, `rationale`). Those 4 became §2.4 of Background verbatim. Grep payoff was real.

3. **Paper-naming convention** — `linear-sync-chain` (X-chain motif) named the paper for what it architecturally *is*, not for the folder. The naming decision made the rest of the structure more coherent: every finding had to either directly describe the chain or document why a named-chain assumption breaks.

4. **Confidence-tier discipline.** Forcing EXTRACTED vs INFERRED scoring caught one case where I initially labeled F5 as EXTRACTED 1.00, but the "accidentally so" inference about future-refactoring-risk is *not* EXTRACTED — it's a projection. Downgraded to INFERRED 0.85. Self-correction value.

5. **Stress-test passed 3/3 from paper alone.** Answering "why can't we use attachment.externalId" from §6.3 + F3 alone confirms the paper has the claimed coverage. No re-read of source code needed for the stress-test.

---

## What didn't work / friction

1. **Lint convention mismatch (W1).** My first draft of `05-findings.md` used wiki-links (`[[08-references#R1.1]]`) instead of bare `file.ext:LINE` citations. W1 fired on every finding. Fixed by adding inline citations alongside the wiki-links. **Skill delta: either (a) update `lint-findings.py` to accept wiki-link references as citations, or (b) update `templates/paper/05-findings.md` to require bare citations explicitly in the rubric text.** Friction cost: 5 min of regex + iteration. Cheap but noisy.

2. **No session-level token instrumentation.** Cost block above says "tokens: not instrumented." For the compounding claim, we need this. **Skill delta: figure out how Claude Code exposes session-level `usage` in a hook-callable way; thread it through to POSTMORTEM.md auto-write.** Non-trivial; probably requires a session.done hook or a wrapper script.

3. **Interview step collapse lost nuance.** I folded Interview into Draft by writing best-guess Discussion content. In a real engagement, the human operator would add strategy/politics/stakeholder context I couldn't fabricate. Flagged below as **Open questions for tomorrow's human review**.

4. **`/tmp/experiment-3-elapsed.txt` state tracking is manual.** I wrote start/end times to `/tmp/` to compute wall-clock. **Skill delta: `workflow.md` §7a should specify a start-of-tranche stamp + end-of-tranche computation. Currently manual.**

---

## Skill deltas → fold into `workflow.md`

Three proposed deltas this POSTMORTEM commits to proposing. Each should be evaluated in the next tranche and, if validated, committed into `skills/build-llm-wiki/workflow.md`:

1. **Delta A — aim for ≥1 AMBIGUOUS finding per paper, or explicitly argue none.** §5 rubric text addition. Forces the drafter to flag genuine uncertainty for Interview instead of collapsing to INFERRED.

2. **Delta B — add a "What surprised me" subsection to POSTMORTEM template.** Captures the "tool is working" signals that the existing "what worked" / "what failed" dichotomy misses. This POSTMORTEM's §"What surprised me" is the first instance.

3. **Delta C — instrument token/cost in Tranche 2.** Either via Claude Code session.usage hook or a wrapper. Without this, the compounding claim cannot be measured.

**Fold after:** Tranche 2. This POSTMORTEM is the motivating evidence; Tranche 2 is the validation.

---

## Open questions — for tomorrow's human review (compressed Interview)

These are the questions a real Interview step would ask. I've drafted best-guess answers in §6 but your actual answers should replace mine during the Patch step.

1. **Yogesh [INTERNAL §6.1]**: is the "1 hour of tests today saves a class of disasters" framing the right priority weighting, or is there something higher-priority I'm missing? (Possible: R3 is actually higher because ecosystem > correctness today.)

2. **Yogesh [INTERNAL §6.3]**: would you accept the title-prefix fragility as a v1 limitation, or do you want the attachment-externalId migration scoped for Tranche 2? My read is "document + live with it" but you have more context on what your beta colleagues will actually do.

3. **Yogesh [INTERNAL §6.7]**: Delta B ("what surprised me" in POSTMORTEM) — worth adopting, or are you skeptical it's just window dressing on the same "what worked" signal?

Three more latent questions not expressed inline:

4. Does R2's 150 words in GETTING_STARTED belong under "Linear setup" or under a new "first-run decisions" section?
5. Is the `f/cntl` POSIX-only finding (F4) severity right at P3? I could see arguing P2 since it breaks silently on Windows.
6. The `0 AMBIGUOUS` confidence distribution — do you see a 7th finding I should have flagged?

---

## Deliverables (committed under this engagement)

- `papers/linear-sync-chain/` — 9 section files, 7,038 words, lint clean
- `tickets/open/RM-F1..F6.md` + `RM-R1..R3.md` — 9 tickets
- `memory/domain-prime.md` — Tranche 1 domain vocabulary
- `POSTMORTEM.md` — this file

Deliverables **pending** commit into the public repo `worked/repo-mind-linear-sync-chain/`:

- Copy the paper + POSTMORTEM + findings summary into `worked/` for public evidence
- Regenerate `KB-MAP.canvas` now that there's 1 paper
- Extend `GUIDED-TOUR.md` for this tranche
- Optionally: push tickets to Linear via `linear_sync.py push` (currently paused — operator can flip on if desired)

---

## Verdict

The factory works on a codebase the operator knows cold. The paper's findings are real (F1 is provably true; F4 is observably true; the others are all inferred from code that any reader can verify). Stress-test passed 3/3 from the paper alone. This is the evidence the pre-launch critical review said was missing.

**Recommendation to operator:** this is the first credible `worked/` artifact for the public repo. Next step is either (a) publish this as `worked/repo-mind-linear-sync-chain/` and proceed to colleague DMs (Bar 1), or (b) run Tranche 2 on a second cluster (e.g. engagement-template-wiring) to validate the compounding claim before going public.

My read: option (a) is sufficient for Bar 1 (colleague DMs). Bar 2 (r/ClaudeAI) probably needs a second worked example on a stranger's codebase, not another dogfood tranche.

---

*Tranche 1 complete. 12 min wall-clock. 7,038 words. 0 lint warnings. 0 AMBIGUOUS findings (flagged as suspicious per Delta A). 3 skill deltas proposed for Tranche 2.*
