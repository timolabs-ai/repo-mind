# Paper — Keycloak SPI subsystem

This directory is the destination for the 8-section Karpathy-style paper produced by `/build-llm-wiki` against the pinned SHA.

See `../spring-keycloak.md` for the case-study overview + findings + recommendations. See `PINNED_SHA.txt` for the exact commit to reproduce against.

## Expected files (produced by the factory run)

- `00-abstract.md` — 200-250 word TL;DR
- `01-introduction.md` — problem, scope, claims
- `02-background.md` — prior context, ServiceLoader in Java, Keycloak history
- `03-methodology.md` — what Repomix + grep + Read surfaced, decision gates at Confirm / Stress-test
- `04-data.md` — counts (128 SPIs, 530 ProviderFactories, 12 registries, 25 `dependsOn()` uses)
- `05-findings.md` — F1-F5 as cited in the case study overview
- `06-discussion.md` — tradeoffs, alternatives the codebase considered and rejected
- `07-recommendations.md` — R1-R3 as cited, plus owner / timeline / effort for each
- `08-references.md` — every `file:LINE-LINE` cited
- `09-appendix.md` — (optional) raw grep counts, excerpts too long for findings

When the paper exists, update `../spring-keycloak.md` to replace "(not yet done)" with real outputs.
