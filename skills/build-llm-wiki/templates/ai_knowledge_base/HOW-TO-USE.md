# How to use this Knowledge Base with an AI agent

> Template shipped by the `build-llm-wiki` skill. The factory writes a codebase-specific version during `/build-llm-wiki` — this file is the shape.

## The core idea

Without a KB, your AI agent searches thousands of files, burns tokens, guesses file paths, and invents method names that don't exist.

**With this KB:** the agent reads one JSON or one trace file, gets exact file paths, and follows your codebase's conventions on the first try.

---

## Quick reference — what to read when

### *"I need to add a new feature"*

```
1. Read: ai_knowledge_base/patterns/*.md
2. Read: ai_knowledge_base/registry/endpoints.json (check for naming conflicts)
3. Read: ai_knowledge_base/annotations/business-rules.md (domain constraints)
4. Follow every convention in the pattern files exactly.
```

These files give your agent every convention it needs to generate correct code on the first try.

### *"Which handler serves path X?"*

```
Read: ai_knowledge_base/registry/endpoints.json
Search for "X" — find the handler with its file path and line number.
```

### *"What entity maps to table Y?"*

```
Read: ai_knowledge_base/registry/entities.json
Search for "Y" — find the entity class with fields, keys, filters, file path.
```

### *"What services does service Z depend on?"*

```
Read: ai_knowledge_base/graphs/service-call-graph.json
Look up "Z" — see every dependency edge with direction and multiplicity.
```

### *"How does the [scenario] flow work end to end?"*

```
Read: ai_knowledge_base/traces/<scenario>.md
Complete call chain: HTTP request → Controller/Handler → Service → DAO → DB,
with file paths and line numbers for every step.
```

### *"What business rules apply before I modify this module?"*

```
Read: ai_knowledge_base/annotations/business-rules.md
Domain constraints the code enforces (or should).
```

### *"What are the common mistakes to avoid?"*

```
Read: ai_knowledge_base/annotations/gotchas.md
Foot-guns specific to this codebase. Often multi-tenant, concurrency,
transaction-boundary, or ORM-lifecycle traps.
```

### *"Why was this design chosen?"*

```
Read: ai_knowledge_base/annotations/decisions.md
Architectural decisions with date + rationale. Don't re-litigate without reading.
```

---

## Using the KB in Claude Code conversations

### Example: *"Add a new endpoint"*

Tell Claude:
```
Read ai_knowledge_base/registry/endpoints.json and find the relevant handler module.
Read ai_knowledge_base/patterns/<handler-pattern>.md for the convention.
Then add a new endpoint following that exact pattern.
```

### Example: *"Understand the impact of changing service Z"*

Tell Claude:
```
Read ai_knowledge_base/graphs/service-call-graph.json.
Find all services that depend on Z.
Summarize blast-radius and affected tests.
```

### Example: *"Debug: why is my data cross-tenant?"*

Tell Claude:
```
Read ai_knowledge_base/patterns/multi-tenancy-pattern.md.
Read ai_knowledge_base/annotations/gotchas.md.
Check my entity for missing filters and tenant-id in the composite key.
```

---

## For custom skills

The KB composes with any Claude Code skill:

| Skill shape | Read these KB files |
|---|---|
| `/scaffold <feature>` | `patterns/*.md` + `registry/endpoints.json` |
| `/trace <scenario>` | `traces/<scenario>.md` + `graphs/service-call-graph.json` |
| `/fix <bug>` | `annotations/gotchas.md` + `annotations/business-rules.md` |
| `/review <PR>` | `patterns/*.md` + `annotations/decisions.md` |

### Boilerplate skill prompt fragment

```
Before generating or modifying any code:
1. Read ai_knowledge_base/patterns/<relevant-pattern>.md
2. Read ai_knowledge_base/registry/<relevant-registry>.json
3. Read ai_knowledge_base/annotations/gotchas.md
4. Follow every convention in the pattern files exactly.
5. Cite file.ext:LINE for every factual claim about the codebase.
```

The `/build-llm-wiki` skill automatically emits an `AGENTS.md` + `CLAUDE.md` at the repo root pointing at this KB — so any agent that reads those files sees the pointer to the KB on session start.

---

## Keeping the KB fresh

### After code changes (recommended before the next AI session)

```bash
./ai_knowledge_base/scripts/generate-registry.sh   # typically <15 seconds
./ai_knowledge_base/scripts/generate-graphs.sh     # typically <10 seconds
```

### Health check

```bash
./ai_knowledge_base/scripts/lint-kb.sh             # pass/fail with details
./ai_knowledge_base/scripts/kb-health-report.sh    # visual dashboard
```

### What the lint checks for

- Registry files exist and are non-empty
- No registry file is older than 30 days (warning) or 90 days (error)
- Counts in registry (`endpoints`, `entities`, `services`) match a fresh extraction
- All pattern, trace, and annotation files referenced from `index.json` exist
- No broken `file:LINE` references (the cited file still exists and has at least that many lines)

### Pre-commit hook (optional)

```bash
cp ai_knowledge_base/scripts/pre-commit-kb-check.sh .git/hooks/pre-commit
```

Fires on every commit. If you changed source files and the KB is stale, the hook flags it. If you changed KB files directly, it runs the validator.

---

## What NOT to do

1. **Don't hand-edit `registry/` or `graphs/` files.** They are auto-generated and will be overwritten on the next `generate-registry.sh` run. Hand-edit `patterns/`, `traces/`, `annotations/` instead — those are the human-curated layer.
2. **Don't skip the KB and search directly.** You'll burn tokens and get less accurate results. If the KB is stale, regenerate it first (one command, seconds).
3. **Don't rely on the KB for real-time state.** If you just changed code, regenerate before your next agent query.
4. **Don't duplicate human docs in here.** `ai_knowledge_base/` is for agent queries; `ai_documentation/` (sibling directory) is for humans reading narrative docs. Different audiences, different layers.
5. **Don't let `raw/` files be edited after drop.** Add new files freely; never modify existing ones. This keeps the Karpathy "immutable source" invariant that makes the KB auditable.
