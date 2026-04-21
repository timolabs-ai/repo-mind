# Business rules

Domain constraints the code enforces (or should). Each rule is the kind of thing that — if violated — produces a correctness bug, not just a test failure.

## Format

```markdown
## Rule: <short imperative name>

**Statement:** <the rule as a single sentence>

**Why:** <why this rule exists — past incident, legal constraint, team convention, business invariant>

**Impact if violated:** <what breaks — data corruption, cross-tenant leak, revenue miscalculation, etc.>

**Enforced by:** `path/to/check.ext:LINE` (or "not currently enforced — flagged as gotcha")

**Added:** YYYY-MM-DD — <who / which tranche discovered it>
```

## Example entries (remove before publishing)

```markdown
## Rule: No cross-tenant data in session scope

**Statement:** Session-scoped state must not contain tenant-identifying values shared across tenants.

**Why:** Incident 2025-03-14 — a ThreadLocal holding tenant ID leaked across async boundaries and produced cross-tenant reads.

**Impact if violated:** P0 data leak. Every production incident on the roadmap that's tagged "cross-tenant" traces back to a violation here.

**Enforced by:** Not enforced in code — relies on the multi-tenancy pattern in `../patterns/multi-tenancy-pattern.md`. See `gotchas.md#threadlocal-across-async` for the foot-gun.

**Added:** 2025-03-20 — post-incident retrospective.
```

## Ownership

Developers write these. Review quarterly — rules rot when the business changes, and a stale business rule is worse than no rule at all (it misleads agents into enforcing obsolete logic).
