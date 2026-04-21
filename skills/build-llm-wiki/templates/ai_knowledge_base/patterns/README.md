# patterns/

Canonical code patterns — "do it this way in this codebase."

One file per pattern. Each file shows:

1. A canonical code example, heavily annotated
2. What to copy verbatim vs. what to customize
3. What NOT to change (and why)
4. 2-3 real files in the codebase that follow the pattern

## Common patterns worth documenting

Not every codebase needs every pattern — include only the ones that actually matter for this codebase.

- `controller-pattern.md` — HTTP handler / route handler shape
- `service-pattern.md` — business-logic service class shape
- `entity-pattern.md` — persistence-layer entity shape
- `query-pattern.md` — data-access query shape (SQL, ORM, GraphQL, etc.)
- `<cross-cut>-pattern.md` — e.g. multi-tenancy, logging, authorization, error-handling

## File structure

```markdown
# <Pattern Name>

## When to use this pattern

<2-3 sentences — what problem this solves, when to reach for it>

## Canonical example

```<language>
// KB: comment explaining the anchor
// KB: another annotation pointing out what's intentional

<real code, 30-80 lines, from the codebase>

// KB: note what to customize vs. copy verbatim
```

## What to copy

- [list of specific lines, annotations, structural choices]

## What to customize

- [specific parts that change per use-case]

## What NOT to change

- [invariants: security checks, audit logging, tenant filters, etc.]

## Examples in the wild

- `path/to/first-real-example.ext:LINE-LINE`
- `path/to/second-real-example.ext:LINE-LINE`
- `path/to/third-real-example.ext:LINE-LINE`
```

## Who writes these

Humans write the first version. Agents keep them aligned — if a pattern's "examples in the wild" files no longer match the pattern, the lint flags it.
