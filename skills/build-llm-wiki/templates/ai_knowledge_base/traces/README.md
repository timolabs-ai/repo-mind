# traces/

End-to-end request/flow traces — human-curated markdown.

One file per meaningful scenario (HTTP endpoint, business flow, lifecycle event).

## File naming

`<scenario-slug>.md` — lowercase, hyphen-separated.

Good examples:
- `order-checkout.md`
- `login-oauth-flow.md`
- `daily-report-generation.md`
- `webhook-receive-and-process.md`

## Required structure

```markdown
# <Scenario Name>

**Trigger:** <HTTP verb + path, scheduled cron, event name, CLI invocation, etc.>
**Actors:** <user, system, external-service>
**Entities touched:** <Entity1, Entity2, ...>

## Flow

### Step 1: <short title>
`<module>.<method>()` → `path/to/file.ext:LINE`

What happens: ...

Decision points: ...

Error paths: ...

### Step 2: ...

## Key invariants

- ...

## Known gotchas

See `../annotations/gotchas.md#<scenario>` for specifics.
```

## Who writes these

Developers write the first version. Agents keep them fresh by reading the current code path and flagging drift when the cited file:line no longer resolves or the flow shape changed.

## Typical count

5-15 traces per engagement. If you have more than 20, split the scenarios into sub-folders by module.
