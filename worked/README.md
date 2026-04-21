# worked/

Inspectable evidence from real factory runs on public OSS codebases. Every finding is
cited as `file.ext:LINE-LINE` against a pinned commit SHA, so you can clone the target
repo, check out the SHA, and verify every citation yourself.

Status (as of 2026-04-21):

| Folder | Target repo | SHA pinned | Factory output |
|---|---|---|---|
| [`keycloak-spi/`](./keycloak-spi/) | [`keycloak/keycloak`](https://github.com/keycloak/keycloak) | `024a9026` | Survey pass — 5 findings + 3 recommendations + 12 verified citations |

More coming as the factory runs on additional stacks (Langflow/FastAPI, Superset/Flask,
Ghost/Express). Each folder contains a self-contained README explaining what's there
and how to reproduce.
