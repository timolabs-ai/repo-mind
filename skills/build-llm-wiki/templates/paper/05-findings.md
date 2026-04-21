---
paper: <% tp.file.folder() %>
section: findings
order: 5
audience: client
status: draft
last_updated: <% tp.date.now("YYYY-MM-DD") %>
---

# 5. Findings

> 400–800 words. **The evidence section.** Numbered findings with citations. NO interpretation here — interpretation goes in [[06-discussion]].
>
> Each finding has:
> 1. A short headline
> 2. A precise statement with **numbers**
> 3. **Confidence tier** (EXTRACTED / INFERRED / AMBIGUOUS) + a float score (0.0–1.0)
> 4. A citation to a source in [[08-references]]
>
> Confidence tiers:
> - **EXTRACTED** (score 0.95–1.00) — a direct, literal, reproducible observation. Anyone can run the cited grep or open the file:LINE and see the finding themselves. No interpretation between code and claim.
> - **INFERRED** (score 0.60–0.90) — an observation that requires cross-referencing 2+ sources OR connecting code structure to design intent. Reasonable, but another reviewer could disagree on framing.
> - **AMBIGUOUS** (score 0.10–0.30) — an observation the author isn't sure about; flagged for Interview or deferred to Discussion.
>
> If you can't quantify a finding, that's a sign it belongs in Discussion (as a hypothesis), not here.

## Finding F1: <Headline>

**Statement**: <Precise claim with at least one number.>

**Evidence**: <2–3 sentences of supporting context. Not interpretation — just the data behind the number.>

**Confidence**: EXTRACTED · **Score**: 1.00

**Source**: [[08-references#R1]]

---

## Finding F2: <Headline>

**Statement**: <Precise claim with at least one number.>

**Evidence**: <2–3 sentences.>

**Confidence**: INFERRED · **Score**: 0.80

**Source**: [[08-references#R2]]

---

## Finding F3: <Headline>

**Statement**: <...>

**Evidence**: <...>

**Confidence**: EXTRACTED · **Score**: 1.00

**Source**: [[08-references#R3]]

---

> Add as many findings as the data supports. Typical paper has 3–7 findings. If >10, the paper should probably split.
>
> Run the confidence-tier lint before finalizing: `python3 ~/.claude/skills/build-llm-wiki/lint/lint-findings.py 05-findings.md`

---

**See also**: [[03-methodology]], [[04-data]], [[06-discussion]], [[08-references]]
