# knowledgebase/

Curated knowledge about **using** repo-mind — patterns, recipes, FAQ, glossary, and decisions that didn't fit in a single documentation page.

Think of this as the project's equivalent of what the factory itself produces for every engagement it runs: a persistent, agent-consumable memory layer that grows with use. Where [`documentation/`](../documentation/) is reference material (how to do X), this folder is semantic memory (why we chose X over Y, what X looks like in the wild, what went wrong when someone tried Z).

## Layout

```
knowledgebase/
├── README.md                      ← you are here
├── patterns/                      ← (planned) recurring extraction patterns worth naming
├── recipes/                       ← (planned) "how do I..." one-page answers
├── faq.md                         ← (planned) questions that came up twice
├── glossary.md                    ← (planned) domain terms: tranche, paper, cluster, POSTMORTEM, stack-pack, ...
└── decisions/                     ← (planned) architectural decisions with dates + rationale
```

## Status

Empty at the moment — this folder is a placeholder waiting for material. As colleagues and early users hit repo-mind and ask questions, their questions + answers land here. The first few entries will come from the first beta rollout.

## Intended audience

- **A new engineer** joining a team that uses repo-mind — read FAQ + glossary + recipes to get productive fast.
- **A curious evaluator** comparing repo-mind against alternatives — read decisions/ to understand *why* the architecture is what it is.
- **Another Claude session** answering a question about repo-mind — the files here are citable, so an AI can ground its answer instead of improvising.

## Not this folder

- **Engagement output** (papers, tickets, memory from running the factory on *a* codebase) — that lives in whichever engagement's `<CODEBASE>-wiki/` directory, not here.
- **Source-of-truth docs** (install, how-to-use) — those live in [`../documentation/`](../documentation/).
- **Strategy / roadmap** — [`../ROADMAP.md`](../ROADMAP.md), [`../PLAN.md`](../PLAN.md).

## Contributing

Spot a missing recipe or pattern? [Open an issue](https://github.com/timolabs-ai/repo-mind/issues) or propose the entry directly in a PR. Entries should be short (1 page max), concrete, and cite real examples wherever possible.
