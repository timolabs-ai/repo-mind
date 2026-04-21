---
paper: <% tp.file.folder() %>
section: methodology
order: 3
audience: internal
status: draft
last_updated: <% tp.date.now("YYYY-MM-DD") %>
---

# 3. Methodology

> 300–800 words. The longest section, often. **Reproducible** is the standard. If a future engineer (or future you) had to re-run this, they could from this section alone.
>
> Required elements:
> 1. **Approach** — what method/framework/tool was used and why
> 2. **Parameters** — every knob that affects the result
> 3. **Decisions** — choices made along the way and what was rejected
> 4. **Validation** — how we verified the method worked
>
> Default audience is **internal** (this section is the craft). Override to `both` only if the client explicitly wants to know how it was done.

## 3.1 Approach

<!-- What method or framework. Why this one over alternatives. -->

## 3.2 Parameters

<!-- Every parameter that affects the result. Be specific. -->

| Parameter | Value | Why |
|---|---|---|
| <param> | <value> | <reason> |

## 3.3 Decisions

<!-- Choices made and rationale. Especially: what was rejected and why. -->

- **Decision**: <what was decided>
  **Rejected**: <what was the alternative>
  **Why**: <rationale>

## 3.4 Validation

<!-- How do we know the method worked? What checks were run? -->

---

**See also**: [[04-data]], [[05-findings]], [[08-references]]
