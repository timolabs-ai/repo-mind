# Decisions

Architectural decisions with date + rationale. Don't re-litigate without reading.

## Format

```markdown
## D-<YYYYMMDD>-<NN>: <short decision name>

**Date:** YYYY-MM-DD
**Decided by:** <name or role>
**Status:** accepted | superseded-by-D-NNN | reverted | under-review

**Context:** <the situation that forced the decision>

**Decision:** <what was chosen, in one sentence>

**Alternatives considered:** <options that were rejected — and why>

**Consequences:** <what this decision makes easy, what it makes hard, what it precludes>

**References:**
- Ticket / issue: <link>
- Related trace: `../traces/<flow>.md`
- Related pattern: `../patterns/<pattern>.md`
```

## Example (remove before publishing)

```markdown
## D-20251017-01: Use composite primary keys with tenant-id as leading column

**Date:** 2025-10-17
**Decided by:** platform team
**Status:** accepted

**Context:** Initial migration from single-tenant to multi-tenant architecture. Queries were leaking across tenants because tenant-id was a regular column.

**Decision:** All multi-tenant entities use a composite primary key with tenant-id as the first column. The ORM then enforces tenant scoping at the session level via filters.

**Alternatives considered:**
- Database-level row-level security — rejected because our DB doesn't support it uniformly across environments.
- Service-layer filter — rejected because ORM lazy-loading bypasses service-layer code.

**Consequences:**
- Makes easy: correct-by-default queries; tenant-id is always in the `WHERE` clause.
- Makes hard: cross-tenant aggregate reports (requires explicit admin-scoped session).
- Precludes: using frameworks / libraries that assume single-column PKs.

**References:** INCIDENT-2025-03-14, `../patterns/multi-tenancy-pattern.md`
```

## Why these matter

Without a decisions log, every newcomer re-argues every old debate. With one, debate moves forward: "we decided X in D-20251017-01 because of Y; has Y changed?"
