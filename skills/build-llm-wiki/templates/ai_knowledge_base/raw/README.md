# raw/

**Immutable** source material. The Karpathy `/raw` pattern.

## Rule

- **Add files freely.** Drop requirements docs, tickets, meeting notes, strategy docs, slides, transcripts — anything that informs the engagement.
- **Never edit files after drop.** If content is wrong, add a correction as a new file with a date suffix (e.g. `requirements-v2-2025-11-03.md`).
- **Cite from here, don't synthesize into here.** The KB's structured layers (`registry/`, `graphs/`, `patterns/`, `traces/`, `annotations/`) are derived. `raw/` is the source.

## Subdirectories

- `requirements/` — product / business requirement docs
- `tickets/` — issue tracker exports relevant to the engagement
- `meeting-notes/` — transcripts, decision-recap notes

Feel free to add more (e.g. `competitor-research/`, `client-interviews/`) as the engagement warrants.

## Why immutable

Auditability: if a finding in `../annotations/decisions.md` cites `raw/meeting-notes/2025-10-17-planning.md`, that file has to still exist in the form it was cited. Editing history is how trust in the KB erodes. If something is wrong, append; don't overwrite.

## What does NOT go here

- **Code** — code stays in its canonical location; papers and traces cite it by path.
- **Generated output** — anything produced by `scripts/generate-*.sh` goes in `registry/` or `graphs/`.
- **Secrets, credentials** — ever. The engagement template's `.gitignore` blocks `.env` files.
