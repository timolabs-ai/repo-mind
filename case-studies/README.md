# case-studies/

Real engagements the factory has produced on household-name open-source codebases. Each case study: the repo + pinned commit SHA, the stack, the cluster analyzed, a Karpathy-style paper with verifiable `file:LINE-LINE` citations, time + token cost, and a reproducibility recipe anyone can run.

Published case studies are OSS-only so every citation can be checked by the reader against real code at a pinned commit.

## Published

_(None yet — rolling out Q2 2026, one per week.)_

## Q2 2026 schedule — one per week

| Week | Stack | Target | File | Status |
|---|---|---|---|---|
| Week 1 | Java Spring | [`keycloak/keycloak`](https://github.com/keycloak/keycloak) | `spring-keycloak.md` | in progress |
| Week 2 | Python FastAPI | [`langflow-ai/langflow`](https://github.com/langflow-ai/langflow) | `fastapi-langflow.md` | planned — week 2 |
| Week 3 | Python Flask | [`apache/superset`](https://github.com/apache/superset) | `flask-superset.md` | planned — week 3 |
| Week 4 | Node Express | [`TryGhost/Ghost`](https://github.com/TryGhost/Ghost) | `express-ghost.md` | planned — week 4 |
| Week 5 | React | [`excalidraw/excalidraw`](https://github.com/excalidraw/excalidraw) | `react-excalidraw.md` | planned — week 5 |
| Week 6 | Go | [`go-gitea/gitea`](https://github.com/go-gitea/gitea) | `go-gitea.md` | planned — week 6 |
| Week 7 | Angular | [`akveo/ngx-admin`](https://github.com/akveo/ngx-admin) | `angular-ngx-admin.md` | planned — week 7 |
| Week 8 | Flutter | [`AppFlowy-IO/AppFlowy`](https://github.com/AppFlowy-IO/AppFlowy) | `flutter-appflowy.md` | planned — week 8 |

## Case-study format

Each case study is a single markdown file. Single-tranche, single-cluster, 1-3 hours of factory time + 30-60 minutes of writeup.

8 sections:

1. **Overview** — URL, pinned commit SHA, stack, scale (files, LOC, entities/handlers/components)
2. **Why this repo** — what's architecturally interesting; what the factory claims to find
3. **Cluster picked** — which architectural slice the tranche targets, and why
4. **What the factory produced** — link to the Karpathy paper (8 section files) in the case study folder
5. **3-5 concrete findings** — each with verifiable `file:LINE-LINE` citations at the pinned SHA
6. **1-3 recommendations** — architectural suggestions with rationale
7. **Time + token cost** — honest numbers (human + agent minutes, input/output tokens)
8. **Reproducibility** — exact command the reader runs to replicate

## Rules

1. **Citations must be real.** Every `file:LINE-LINE` reference must resolve against the pinned SHA. Zero tolerance for hallucinated cites.
2. **Pinned commit SHA required.** OSS repos move; fix the SHA so the paper stays reproducible.
3. **Fair-use commentary only.** No verbatim copying of source beyond short cited snippets.
4. **License + attribution in every case-study header.**
5. **Maintainer override:** if a repo maintainer objects after publication, immediately pull the case study and substitute a fallback target from the list below.

## Fallback targets (swap if a primary is unsuitable)

- Spring → `jenkinsci/jenkins`, `dependency-track/dependency-track`
- FastAPI → `tiangolo/full-stack-fastapi-template`, `fastapi-users/fastapi-users`
- Flask → `getredash/redash`
- Express → `strapi/strapi`, `directus/directus`
- React → `appsmith-community/appsmith`
- Go → `pocketbase/pocketbase`, `traefik/traefik`
- Angular → `storybookjs/storybook` (Angular packages), `valor-software/ngx-bootstrap`
- Flutter → `immich-app/immich` (mobile)
