# Presentations

Three layers, intentionally separated:

## `framework/`

Shared visual language. Use as-is; every deck extends it.

- `framework.css` — dark theme palette, slide layout, typography, box/grid/table classes, animations, print fallback
- `framework.js` — navigation (arrow keys, click zones, Home/End), progress bar + slide counter update

Copy these inline into your HTML if distributing as a single file, or link them via `<link rel="stylesheet">` if shipping as a folder.

## `templates/`

Starting points. Duplicate one, rename, fill in content.

- `deck-template.html` — generic slide deck (8 slides, covers the common patterns: title, section header, metrics, 2×2 grid, callouts, list, code block, closing)
- `handoff-template.html` — guided tour deck (DO / SEE / WHY structure per station). For onboarding someone to an engagement.
- `cockpit-template.html` — single-page dashboard (NOT a slide deck). Status bar, 3-panel grid, pipeline flow. For visualizing engagement state at a glance.

Placeholders use `{{NAME}}` convention. Replace with your content.

## `examples/`

Moved to `_private/presentations-examples/` (git-ignored) — the existing example decks reference a proprietary client engagement and cannot be distributed publicly. Genericized public examples using OSS case studies (Keycloak, Langflow, etc.) will replace them as case studies ship.

For templates to start from, use `templates/` above — all three templates use `{{PLACEHOLDER}}` conventions with no engagement-specific content.

These examples are intentionally specific to one engagement — that's what makes them concrete. Don't try to generalize them; look at the patterns and build your own version.

## How to build a new deck

1. Decide which template fits: generic slides → `deck-template.html`; guided walkthrough → `handoff-template.html`; dashboard → `cockpit-template.html`
2. Copy the template to your engagement's `presentation/` folder, rename (e.g., `client-briefing.html`)
3. Either copy `framework.css` + `framework.js` into your engagement's folder OR link the absolute path on your dev machine OR inline them in the HTML for single-file portability
4. Replace `{{PLACEHOLDERS}}` with your content
5. Add or remove slides by duplicating the pattern
6. Open in browser — arrow keys navigate, click left/right to move, Home/End for first/last slide
7. For PDF export: Ctrl/Cmd+P, "Save as PDF" — the `@media print` styles kick in automatically

## Conventions

- **Dark first.** All decks assume dark theme. Print styles override for PDF.
- **One idea per slide.** If you need more than one, split.
- **Gentle jargon.** For unfamiliar terms, use `<span class="term">name</span><span class="star">*</span>` on first use + an inline definition. Per-deck glossaries belong in the first few slides, not at the end.
- **Cite data.** Metrics come from `orchestrator.py status` or `airtable_sync.py verify`. Paste the real numbers; don't invent.
- **Check for leaks.** Before publishing: `grep -i <confidential-terms> your-deck.html`.
