#!/usr/bin/env python3
"""
lint-findings.py — Heuristic check for feature-bullet-shaped findings.

Enforces the `feedback_findings_analytical.md` memory's rule: a Finding
should name a pattern, decoupling, constraint, or tension — it should NOT
enumerate what a thing "supports" or "provides". Feature-bullet findings
are the single most common regression in code-archaeology papers.

Heuristics (each match raises an advisory warning, not a hard error):
  W1 — Finding body has no `file.ext:LINE` citation at all
  W2 — Statement opens with an enumeration verb
       (supports/provides/includes/contains/has/offers/allows)
  W3 — Statement is <40 words (likely a bullet, not an observation)
  W4 — Statement has no analytical term
       (because/via/through/decouples/enables/tension/constraint/pattern/...)

False positives are expected. The script's job is to draw human attention
to Findings that MIGHT be feature-bulleted, not to reject papers. Exit 0
is always used unless usage error.

Addresses POSTMORTEM delta #5 from wiki-experiment-vanna.

Usage:
    python3 lint-findings.py <findings.md> [<findings2.md> ...]

Exit codes:
    0 — always (warnings are advisory)
    2 — usage error
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

FINDING_HEADING_RE = re.compile(
    r"^##\s+(?:F\d+\b|Finding\s+\d+\b)",
    re.IGNORECASE,
)
CITATION_RE = re.compile(
    r"[\w./\-]+\.(?:py|java|rs|go|ts|tsx|js|jsx|kt|rb|cs|cpp|cc|h|hpp|swift|scala|sql)"
    r"\s*:\s*\d+",
    re.IGNORECASE,
)
ENUM_START_RE = re.compile(
    r"^\s*(?:\*\*)?(?:it\s+)?(supports|provides|includes|contains|has|offers|allows|exposes|ships)\b",
    re.IGNORECASE,
)
ANALYTICAL_TERMS = frozenset(
    {
        "because",
        "via",
        "through",
        "decouples",
        "decoupling",
        "decoupled",
        "couples",
        "coupling",
        "enables",
        "implies",
        "tradeoff",
        "trade-off",
        "tension",
        "constraint",
        "pattern",
        "abstraction",
        "primitive",
        "invariant",
        "hook",
        "pipeline",
        "delegates",
        "inherits",
        "overrides",
        "middleware",
        "dependency",
        "injection",
        "contract",
        "boundary",
        "symmetry",
        "reentrant",
        "lifecycle",
        "precondition",
        "rationale",
        "architectural",
        "orthogonal",
        "composition",
        "composable",
        "indirection",
        "seam",
    }
)


def split_findings(text: str) -> list[tuple[str, str]]:
    """Return [(heading, body), ...] for each H2 that looks like a Finding."""
    out: list[tuple[str, str]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if FINDING_HEADING_RE.match(lines[i]):
            heading = lines[i].strip()
            body_start = i + 1
            i += 1
            while i < len(lines) and not lines[i].startswith("## "):
                i += 1
            body = "\n".join(lines[body_start:i]).strip()
            out.append((heading, body))
        else:
            i += 1
    return out


def extract_statement(body: str) -> str:
    """Pull the full Statement block — from **Statement**: up to the next
    **Evidence** / **Source** / **Reason** / **Why** header, or end of body.

    Falls back to concatenating all non-code, non-quote paragraphs before
    the first structured section marker.
    """
    # Structured template: capture everything between **Statement** and the next **Section**
    m = re.search(
        r"\*\*Statement\*\*\s*:?\s*(.*?)(?=\*\*(?:Evidence|Source|Reason|Why|Citation)\*\*|\Z)",
        body,
        re.DOTALL | re.IGNORECASE,
    )
    if m and m.group(1).strip():
        return m.group(1).strip()

    # Fallback: walk the body line-by-line, skipping code fences and quote blocks,
    # stopping at the first "**Xxxx**:" section header.
    collected: list[str] = []
    in_fence = False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if re.match(r"^\*\*[A-Z][a-z]+\*\*\s*:", line):
            break
        stripped = line.strip()
        if stripped and not stripped.startswith(">"):
            collected.append(stripped)
    return " ".join(collected).strip()


def check_finding(heading: str, body: str) -> list[str]:
    warnings: list[str] = []
    statement = extract_statement(body)

    if not CITATION_RE.search(body):
        warnings.append("W1 no `file.ext:LINE` citation anywhere in Finding body")

    first_line = statement.split("\n", 1)[0]
    if ENUM_START_RE.match(first_line):
        warnings.append(f"W2 opens with enumeration verb — {first_line[:60]!r}")

    word_count = len(statement.split())
    if word_count < 40 and word_count > 0:
        warnings.append(
            f"W3 statement is {word_count} words (<40) — probably a bullet, not an observation"
        )

    lower = statement.lower()
    if statement and not any(term in lower for term in ANALYTICAL_TERMS):
        warnings.append(
            "W4 no analytical term in statement "
            '(e.g. "because", "via", "decouples", "enables", "tension")'
        )

    return warnings


def main() -> int:
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <findings.md> [<more.md> ...]", file=sys.stderr)
        return 2

    total_warnings = 0
    total_findings = 0
    for arg in sys.argv[1:]:
        path = Path(arg)
        if not path.is_file():
            print(f"Skipping (not a file): {path}", file=sys.stderr)
            continue
        text = path.read_text(encoding="utf-8")
        findings = split_findings(text)
        if not findings:
            print(f"{path.name}: no Findings headings detected (expected `## F<N>` or `## Finding <N>`)")
            continue
        total_findings += len(findings)

        file_warnings: list[tuple[str, list[str]]] = []
        for heading, body in findings:
            warnings = check_finding(heading, body)
            if warnings:
                file_warnings.append((heading, warnings))

        if file_warnings:
            print(f"{path.name}: {len(findings)} Finding(s), {sum(len(w) for _, w in file_warnings)} warning(s)")
            for heading, warnings in file_warnings:
                short = heading.replace("## ", "").split(" — ")[0]
                print(f"  {short}")
                for w in warnings:
                    print(f"    {w}")
                total_warnings += len(warnings)
        else:
            print(f"{path.name}: {len(findings)} Finding(s), clean ✓")

    print()
    print(
        f"Total: {total_findings} Finding(s), {total_warnings} warning(s). "
        "Warnings are advisory — review each for false positives."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
