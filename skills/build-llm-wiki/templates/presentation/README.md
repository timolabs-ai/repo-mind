# presentation/

Live-presentation HTML decks. **Different from `ai_showcase/`** — see below.

## Two files

| File | Purpose | Audience | When to use |
|---|---|---|---|
| `kb-proof.html` | *"Here's what we found."* Headline findings + severity counts + risk surface. | Leadership, stakeholders | A 30-minute walkthrough after the first 1-3 tranches — the engagement's first public read-out |
| `kb-tour.html` | *"Here's how to use it."* Walk through a paper, the MCP tool, the Canvas. | Engineering team | An onboarding session for a new teammate, or a team show-and-tell after the engagement ships |

## presentation/ vs. ai_showcase/ — pick by audience + cadence

| | `presentation/` | `ai_showcase/` |
|---|---|---|
| **Mode** | Live-demo slide deck (Ben Evans style — one page, arrow-key nav) | Interactive browse (SPA with graph viz, search) |
| **Audience** | A room in a meeting | One person at a laptop |
| **Cadence** | Built once per major milestone, presented live | Always-on, always browseable |
| **Depth** | 10-30 slides of headline material | Every paper, every finding, every registry record |
| **Trigger** | Manual — "we have a board meeting next week" | Automatic — rebuilt on every tranche via `rebuild-showcase.sh` |

Both are valuable. Both are cheap to maintain once the data pipeline exists (both read from the same KB JSON). The presentation decks are for the moments when the engagement has to be *told*; the showcase is for the moments when someone wants to *explore*.

## Templating tokens

Same set as `ai_showcase/` — the factory substitutes both when rendering:

```
{{ENGAGEMENT_NAME}}         {{CODEBASE_NAME}}         {{PINNED_SHA}}
{{N_PAPERS}}                {{N_FINDINGS}}             {{N_CRITICAL}}
{{N_RECOMMENDATIONS}}       {{N_TICKETS}}              {{TOTAL_WORDS}}
{{SHOWCASE_LAST_BUILT}}     {{REPO_MIND_URL}}
```

Plus headline content per tranche, pulled from each paper's `00-abstract.md` and `05-findings.md`.

## Theme

Both decks link to `../ai_showcase/_shared.css` for dark-theme parity. No separate styling; `presentation/` and `ai_showcase/` look like the same product on different pages.

## Controls

- Arrow keys: → next slide, ← previous slide
- Home / End: jump to start / end
- Esc: show overview (if implemented)
- Click-right-half / click-left-half: forward / back (touchscreen-friendly)

Standard single-page-deck conventions; no external JS library required beyond what the HTML embeds inline.

## How to present

```bash
# Option 1 — open in browser directly
open <wiki>/presentation/kb-proof.html

# Option 2 — serve locally (cleaner URLs, works with relative asset paths)
cd <wiki>
python3 -m http.server 8000
# → http://127.0.0.1:8000/presentation/kb-proof.html

# Option 3 — project on a screen, present-mode (Cmd+Shift+F fullscreen in most browsers)
```
