# <ID>: <short descriptive title>

| Field | Value |
|---|---|
| Type | bug \| finding \| refactor \| factory-delta \| skill-delta \| learning \| observation \| question |
| Severity | critical \| high \| medium \| low |
| Status | triage \| ready \| in-progress \| in-review \| resolved \| closed |
| Source | `path/to/file.ext:LINE` or `PHASE-1-STATUS.md#F<N>` or `POSTMORTEM.md§5` |
| Origin | Phase 1 Survey \| Phase 0 tightening \| Phase 0.5 bootstrap \| interview gap \| manual observation |
| Created | YYYY-MM-DD |
| Tags | multi-tenant, hibernate, thread-safety, java-21, dao, spring, reflection, dead-code, migration |
| Linked | <other ticket IDs, comma-separated, or None> |

## Problem

What's wrong, or what's the observation. One paragraph, plain English, no jargon unless it's the subject.

## Evidence

`file.ext:LINE` citations, concrete code quotes, grep results, tool outputs. This is the proof section — every claim here has a link back to the code or a prior document. No speculation; if you're not sure, say so explicitly.

## Proposed Solution

How to fix it (for bugs / refactors) or how to act on it (for findings / observations). For `question` tickets, this is the answer template awaiting client input. For `learning` tickets, this is the crystallized principle itself.

## Acceptance Criteria

- [ ] Criterion 1 (testable / verifiable)
- [ ] Criterion 2

## Dependencies

- <other ticket ID>: <why it blocks or relates> — or None
