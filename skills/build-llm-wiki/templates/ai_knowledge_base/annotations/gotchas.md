# Gotchas

Foot-guns specific to this codebase. The kind of thing a new engineer will trip over and lose half a day to — unless they read this file first.

## Format

```markdown
## Gotcha: <short memorable name>

**The trap:** <what goes wrong>

**Why it's a trap:** <the misleading signal — what looks fine but isn't>

**How to avoid it:** <the right pattern, often a cross-link to `../patterns/*.md`>

**Where it bites:** `path/to/example-of-the-trap.ext:LINE-LINE`

**Added:** YYYY-MM-DD
```

## Common gotcha categories to populate

- **ORM lifecycle** — `CascadeType.ALL`, lazy loading across session boundaries, detached entities
- **Concurrency** — ThreadLocal across async, mutable shared state, race conditions in init order
- **Multi-tenancy / row-level security** — missing tenant filter, composite-key omissions, bypass via admin path
- **Transactions** — nested-transaction surprises, rollback-only semantics, TransactionSynchronizationManager quirks
- **Framework idiosyncrasies** — e.g. Spring's `@Transactional` on private methods silently doesn't work
- **Serialization** — Jackson vs. Gson vs. custom, null-vs-missing-field, cyclic references
- **Error handling** — exception swallowing, status code conflation (404 vs. 403), retry loops without backoff

## Why gotchas matter more than general best-practice docs

General-purpose "clean code" advice is everywhere. What's specific to *this* codebase is what burns hours. Every gotcha here should reference at least one real file where someone already hit the trap — so future readers can verify "yes, this is the real shape."
