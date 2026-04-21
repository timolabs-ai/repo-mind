---
paper: <% tp.file.folder() %>
section: data
order: 4
audience: internal
status: draft
last_updated: <% tp.date.now("YYYY-MM-DD") %>
---

# 4. Data

> 200–500 words. What was measured, on what, with what filters. Distinct from Methodology — Methodology is *how*, Data is *what*.
>
> Required elements:
> 1. **Source** — where the data came from
> 2. **Scope** — time range, units, filters
> 3. **Cleaning** — what was excluded, normalized, transformed
> 4. **Final dataset** — how many units after cleaning

## 4.1 Source

<!-- Where the data came from. System name, export format, how obtained. -->

## 4.2 Scope

| Property | Value |
|---|---|
| Time range | <start> – <end> |
| Units | <e.g., tickets, customers, transactions> |
| Source system | <e.g., Freshservice> |
| Format | <e.g., parquet, CSV> |

## 4.3 Cleaning and filters

<!-- What was excluded? What was normalized? Why? -->

- Excluded: <category> (reason: <reason>)
- Normalized: <field> (transform: <transform>)
- Joined: <other source>

## 4.4 Final dataset

<!-- After cleaning, how many units of analysis? -->

- **N = <number>** (down from <original number>)
- Coverage: <X% of <population>>

---

**See also**: [[03-methodology]], [[05-findings]]
