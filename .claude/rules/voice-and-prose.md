# Voice and prose rules

Scope: README.md, GETTING_STARTED.md, ROADMAP.md, ARCHITECTURE.md, any file under `skills/*/SKILL.md` intro, and any text a stranger sees when they land on the GitHub page.

## Audience

Two readers. Every sentence must work for both.

1. Senior engineer skimming on GitHub for 15 seconds. Wants to know: what does this do, why should I care, what does it cost to try.
2. YC partner reading the hero paragraph. Wants to know: what is the insight, who is it for, why now.

If a sentence works for a marketing blog but not for an engineer reading a dev tool's README, rewrite it.

## Hard rules

No emoji in prose. Anywhere. Enforced by `lint_no_emoji`.

No marketing-smell words. Enforced by `lint_marketing_smell`. The full blocked list (18 words):

`cockpit, synergy, seamlessly, delightful, unleash, revolutionize, effortlessly, cutting-edge, best-in-class, game-changing, robust, leverage (as a verb), empower, elevate, unlock (as metaphor), supercharge, wondrous, magical`

No "we" when the project is solo+Claude. Write "repo-mind does X", not "we do X". Authorship honesty matters to the audience; collective pronouns read as false.

## Soft rules (advised by `lint_ai_smell.py`)

Em-dash density: more than one em-dash per 200 words reads as AI prose. Use periods.

"Let's dive" openings, "Let's explore", "Let's talk about" -- delete. Get to the sentence.

Triadic stacks ("fast, reliable, and scalable"). Pick one adjective that carries weight.

"Not just X, but Y" -- overused pivot. Rewrite as two sentences.

## Examples

Before: `repo-mind seamlessly empowers engineering teams to unlock insights from their codebase.`
After: `repo-mind makes any codebase AI-queryable.`

Before: `We leverage cutting-edge AI to deliver a delightful developer experience.`
After: `repo-mind ships two Claude Code skills. One installs the KB layer. One generates the wiki.`

Before: `Not just a documentation tool -- a game-changing knowledge platform.`
After: `repo-mind is a documentation generator. It outputs an 8-section paper per codebase.`

## Rule codes

Anchors below exist so lint output URLs resolve. Full context is in the sections above.

## E001 -- no emoji in prose

Blocking. Emoji never appear in markdown prose, commits, or PR titles. The lint scans `*.md` outside `worked/**`, `.claude/**`, `.githooks/**`. Fenced code blocks are skipped. Rationale: two-reader audience (senior engineer, YC partner) -- emoji breaks the tone for both.

## E002 -- marketing-smell word

Blocking. 18-word blocklist above, plus `leverage` (verb only) and `unlock` (metaphor only). Scans `*.md`, `*.py`, `*.js`, `*.html`. Content inside fenced code blocks is skipped. Rationale: marketing diction reads as slop to the engineer audience and as vapour to the investor audience.

## W001 -- em-dash density

Advisory. More than 5 em-dashes per 100 words across a file's prose is flagged. The character `—` (U+2014) is the AI tell; prefer periods. Density threshold is 5/100 because the lint is conservative; the prose target in the soft rules is stricter.

## W002 -- AI-phrase opener

Advisory. Opening a sentence with "Let's dive", "Let's explore", "In conclusion", "In summary", "At the end of the day", "It's worth noting", "Buckle up", or "That said," is flagged. Delete the opener; start with the sentence.

## W003 -- triadic stack

Advisory. Paragraphs with more than two `X, Y, and Z` constructions are flagged. Pick the one adjective that carries the weight and drop the other two.

## W004 -- "Not just X, but Y"

Advisory. The rhetorical pivot "not just X, but Y" appearing more than twice in one file is flagged. Rewrite as two declarative sentences.
