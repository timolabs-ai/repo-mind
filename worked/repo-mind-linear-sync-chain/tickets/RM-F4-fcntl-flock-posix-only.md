# RM-F4: `fcntl.flock` on `.ticket-lock` — safe multi-terminal; POSIX-only dependency undocumented

| Field | Value |
|---|---|
| Type | finding |
| Severity | medium |
| Status | ready |
| Source | `papers/linear-sync-chain/05-findings.md#F4` + `tools/orchestrator.py:127-172` |
| Origin | Tranche 1 Draft |
| Created | 2026-04-21 |
| Tags | concurrency, atomicity, fcntl, posix, windows, documentation |
| Linked | —  |

## Problem

TicketLock uses `fcntl.flock` (POSIX-only). Windows will raise `ImportError` on `import fcntl`. No fallback, no docs. README's "Requirements" says `python3 npx git` — should add "POSIX filesystem (macOS / Linux; Windows via WSL2 only)."

## Evidence

`tools/orchestrator.py:127-172` — TicketLock uses `fcntl.flock(self.fh, fcntl.LOCK_EX | fcntl.LOCK_NB)`. Paper §6.4 flags the documentation gap.

## Proposed Solution

1. Add POSIX-only note to README Requirements section (one line).
2. Optional: implement `msvcrt.locking` Windows fallback — but deferred; macOS/Linux is the primary target.

## Acceptance Criteria

- [ ] README's "Requirements" line includes POSIX filesystem note
- [ ] Optional follow-up ticket for Windows fallback if demand arises

**Confidence:** EXTRACTED · **Score:** 1.00
