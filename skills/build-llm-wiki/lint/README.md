# build-llm-wiki lint scripts

Living lint scripts that catch common failure modes in generated papers. Both are **advisory** for their warning outputs and intentionally simple — extend them when a new failure mode is hit in a real run.

Added 2026-04-12 during a past Java engagement (Phase 0) to address POSTMORTEM deltas #5 and #7 from the `wiki-experiment-vanna` run.

## `lint-anchors.py` — wikilink validator

Parses every `[[file#anchor]]`, `[[file]]`, and `[[#anchor]]` wikilink in a paper folder. Resolves the destination file and verifies the anchor corresponds to a heading slug in the destination.

```bash
python3 ~/.claude/skills/build-llm-wiki/lint/lint-anchors.py <paper-folder-or-file>
```

**Features**:
- Handles relative paths (`[[../../BENCHMARK.md]]`) for out-of-vault refs
- Normalizes dot/hyphen equivalence in section numbers (`1.4` ↔ `1-4`)
- Handles slash-as-separator in headings (`src/vanna/` ↔ `src-vanna`)
- Short-prefix anchor matching (`[[file#F1]]` matches `## F1 — The Agent is a ...`)
- Ignores wikilinks inside fenced code blocks and inline code spans

**Exit codes**:
- `0` — all wikilinks resolve
- `1` — one or more unresolved (hard error — fix before shipping the tranche)
- `2` — usage error

**Known failure modes it caught in the vanna reference run** (smoke test 2026-04-12):
- `[[../../../BENCHMARK.md]]` × 2 — genuine broken relative path (off by one `../`)

## `lint-findings.py` — feature-bullet heuristic

Reads a `05-findings.md` file, extracts each Finding's Statement, and applies four heuristics. All outputs are **advisory warnings** — review each for false positives.

```bash
python3 ~/.claude/skills/build-llm-wiki/lint/lint-findings.py <findings.md> [<more.md> ...]
```

**Warnings**:
- **W1** — Finding body has no `file.ext:LINE` citation at all (probably missing grounding)
- **W2** — Statement opens with an enumeration verb (`supports`, `provides`, `includes`, `contains`, `has`, `offers`, `allows`, `exposes`, `ships`) — classic feature-bullet smell
- **W3** — Statement is <40 words (probably a bullet, not an observation)
- **W4** — Statement has no analytical term (`because`, `via`, `through`, `decouples`, `enables`, `tension`, `constraint`, `pattern`, `abstraction`, `primitive`, `hook`, `pipeline`, `delegates`, `lifecycle`, `precondition`, `rationale`, `architectural`, `orthogonal`, `composition`, `indirection`, `seam`, ...)

**Exit code**: always `0`. These are prompts for human review, not blockers.

**Known false positive modes** (from vanna reference run smoke test):
- W1 false-positive when a Finding cites only `.md` references and `08-references` entries without inline `.py:LINE` — the Finding might still be well-grounded, just differently. Review manually.

## Iteration policy

These scripts are **living code**. When Tranche N of a past engagement (or any future codebase) hits a failure mode the scripts don't catch, add the heuristic to the script and document the delta in that run's `POSTMORTEM.md`. Over time they should converge on the set of regressions most worth catching automatically.

Don't let false positives drive you to loosen the heuristics too much — the point is to draw attention, and a mild over-flag is cheaper than a miss.

## Dependencies

Python 3.10+ (uses `set[str]`, `Path | None` union syntax). Standard library only. No `pip install` needed.
