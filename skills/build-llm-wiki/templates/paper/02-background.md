---
paper: <% tp.file.folder() %>
section: background
order: 2
audience: client
status: draft
last_updated: <% tp.date.now("YYYY-MM-DD") %>
---

# 2. Background

> 200–500 words. Prior context — the state of the world *before* this work. No opinions, no interpretation. Just facts the reader needs to understand the rest of the paper.
>
> Cite sources via `[[08-references#R1]]`-style links to entries in the References section.

## 2.1 Domain context

<!-- What is the domain / system / business this paper is about? -->

## 2.2 Prior state

<!-- What was the situation before our work began? Numbers, dates, who-knew-what. -->

## 2.3 Existing artifacts and stakeholders

<!-- What was already in place (tools, reports, decisions)? Who are the relevant stakeholders? -->

## 2.4 Rationale preserved in code (author-written)

<!--
Top 10-20 hits from the rationale-grep substep in Survey (workflow.md §1).
These are the WHY/NOTE/HACK/TODO/FIXME/XXX/HISTORY comments surviving in the
cluster's source. They capture team knowledge that nobody else has written
down — often older than any documentation.

Format: `- file.ext:LINE — <comment author's words, verbatim>`

Example:
- `services/src/.../DefaultKeycloakSessionFactory.java:103` — "Component factory must be initialized first, so that postInit in other factories can use component factories."
- `server-spi/src/.../ProviderFactory.java:52` — "TODO: this cast is safe because loadFactories filters by provider class, but we should make the type explicit when the next refactor lands."

If the grep returns 0 hits, say so explicitly ("no surviving rationale
comments in the cluster — this is itself a finding worth flagging").
-->

---

**See also**: [[01-introduction]], [[03-methodology]]
