# Security Policy

Report vulnerabilities privately. Do not open a public GitHub issue for security problems.

## Reporting a vulnerability

Primary channel: open a private GitHub security advisory at
`https://github.com/timolabs-ai/repo-mind/security/advisories/new`.

Fallback: email `mahesh@amotion.ai` with subject `[repo-mind security]`.

## What to include

Fill in as much of this template as you can:

- Component affected (skill, tool, install script, hook)
- Version or commit SHA
- Reproduction steps (minimum reproducing case)
- Impact (credential leak, RCE, unauthorized access, etc.)
- Suggested fix (optional)

## Response timeline

- Initial acknowledgement within 72 hours of report.
- Triage and severity assessment within 7 days.
- Fix target: 30 days for critical, 90 days for medium or low.
- You get credited in the fix commit and the security advisory unless you prefer anonymity.

## Scope

In scope:

- The two shipped skills: `onboard-codebase`, `build-llm-wiki`.
- `install.sh`.
- `tools/mcp_server/` — code that runs inside users' Claude Code sessions.
- `tools/linear_sync.py` — handles credentials.
- `.githooks/` and `.claude/hooks/` — run on contributor machines.

## Out of scope

- `worked/` — analyses of third-party codebases. Security issues in those upstream codebases should be reported to the upstream maintainers.
- `case-studies/` — draft write-ups.
- `internal/` — gitignored, not shipped.
- Vulnerabilities in dependencies (Repomix, FastMCP, etc.) — report upstream. We will pin around them once upstream ships a fix.

## Safe harbor

Good-faith security research on the in-scope surface above will not be pursued legally. If you follow this policy — private report, no public disclosure before a fix, no data exfiltration beyond what is needed to demonstrate the issue, no disruption of other users — we treat your work as authorized. If you are unsure whether an action is covered, ask first via the reporting channels above. We will work with you in good faith, and we ask the same in return.
