#!/usr/bin/env python3
"""
lint_ai_smell.py
================

What it checks:
    Prose patterns that scream AI-generated content, in *.md only.

    W001  em-dashes density > 5 per 100 words.
    W002  AI-phrase openers at start of a sentence
          ("Let's dive", "Let's explore", "In conclusion", "In summary",
           "At the end of the day", "It's worth noting", "Buckle up",
           "That said,").
    W003  triadic-stack overload — pattern `X, Y, and Z` appearing more
          than twice in one paragraph.
    W004  "Not just X, but Y" structure — flag when it occurs more than
          twice in one file.

What it allows:
    - `worked/**`, `case-studies/**`.
    - Content inside fenced code blocks (```).

Behavior:
    By default exits 0 even when warnings are present (soft warnings).
    `--strict` promotes warnings to errors (exit 1).

Rule codes:
    W001, W002, W003, W004 (all warnings).
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from typing import Iterable, List, Tuple


ALLOWED_PREFIXES = (
    "worked/",
    "case-studies/",
)

RULE_URL = (
    "https://github.com/timolabs-ai/repo-mind/blob/main/"
    ".claude/rules/voice-and-prose.md"
)

AI_OPENERS = [
    "Let's dive",
    "Let's explore",
    "In conclusion",
    "In summary",
    "At the end of the day",
    "It's worth noting",
    "Buckle up",
    "That said,",
]

# Compile a regex to find these openers at sentence start.
# Sentence start = start of line OR after `.`/`!`/`?` + whitespace.
AI_OPENER_RE = re.compile(
    r"(?:(?<=^)|(?<=[.!?]\s)|(?<=[.!?]\s\s))(" + "|".join(re.escape(s) for s in AI_OPENERS) + r")",
    re.MULTILINE | re.IGNORECASE,
)

TRIADIC_RE = re.compile(r"\b\w+,\s+\w+,\s+and\s+\w+\b", re.IGNORECASE)
NOT_JUST_BUT_RE = re.compile(r"\bnot just\b.+?\bbut\b", re.IGNORECASE)
EM_DASH = "—"
WORD_RE = re.compile(r"\b\w+\b")


def staged_files(exts: Iterable[str]) -> List[str]:
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
        capture_output=True,
        text=True,
        check=False,
    )
    exts = tuple(exts)
    return [f for f in out.stdout.splitlines() if f.endswith(exts)]


def all_markdown(root: str) -> List[str]:
    collected: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in filenames:
            if fn.endswith(".md"):
                collected.append(os.path.relpath(os.path.join(dirpath, fn), root))
    return collected


def is_allowed(path: str) -> bool:
    normalized = path.replace("\\", "/")
    return any(normalized.startswith(p) for p in ALLOWED_PREFIXES)


def strip_code_fences(lines: List[str]) -> List[Tuple[int, str]]:
    """Return [(lineno, line)] excluding fenced-code-block content."""
    out: List[Tuple[int, str]] = []
    in_fence = False
    for idx, line in enumerate(lines, start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        out.append((idx, line))
    return out


def paragraphs(prose_lines: List[Tuple[int, str]]) -> List[Tuple[int, str]]:
    """Group consecutive non-blank prose lines into paragraphs.
    Returns [(first_lineno, joined_text)]."""
    paras: List[Tuple[int, str]] = []
    buf: List[str] = []
    first_line: int | None = None
    for lineno, line in prose_lines:
        if line.strip() == "":
            if buf:
                paras.append((first_line or lineno, " ".join(buf)))
                buf = []
                first_line = None
        else:
            if first_line is None:
                first_line = lineno
            buf.append(line.rstrip("\n"))
    if buf and first_line is not None:
        paras.append((first_line, " ".join(buf)))
    return paras


def check_file(path: str) -> List[Tuple[str, int, str]]:
    violations: List[Tuple[str, int, str]] = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
    except OSError as exc:
        print(f"{path}:0: W000 could not read file ({exc})", file=sys.stderr)
        return violations

    prose_lines = strip_code_fences(lines)

    # W001 — em-dash density across full prose
    prose_text = "\n".join(l for _, l in prose_lines)
    total_words = len(WORD_RE.findall(prose_text))
    em_dashes = prose_text.count(EM_DASH)
    if total_words >= 100 and em_dashes / (total_words / 100.0) > 5:
        density = em_dashes / (total_words / 100.0)
        violations.append(
            (path, 1, f"W001 em-dash density {density:.1f} per 100 words ({em_dashes} dashes / {total_words} words) — See: {RULE_URL}#W001")
        )

    # W002 — AI openers at sentence start (per line so we get real line numbers)
    for lineno, line in prose_lines:
        for m in AI_OPENER_RE.finditer(line):
            violations.append(
                (path, lineno, f"W002 AI-phrase opener {m.group(1)!r} — See: {RULE_URL}#W002")
            )

    # W003 — triadic stack: count per paragraph
    for first_line, text in paragraphs(prose_lines):
        matches = TRIADIC_RE.findall(text)
        if len(matches) > 2:
            violations.append(
                (path, first_line, f"W003 triadic stack ({len(matches)} occurrences in paragraph) — See: {RULE_URL}#W003")
            )

    # W004 — "not just X, but Y" > 2 occurrences in file
    not_just_matches = NOT_JUST_BUT_RE.findall(prose_text)
    if len(not_just_matches) > 2:
        violations.append(
            (path, 1, f"W004 'not just X but Y' structure ({len(not_just_matches)} occurrences) — See: {RULE_URL}#W004")
        )

    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint: AI-smell prose patterns.")
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors.")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()

    if args.staged:
        targets = staged_files([".md"])
    elif args.files:
        targets = [f for f in args.files if f.endswith(".md")]
    else:
        targets = all_markdown(".")

    targets = [f for f in targets if not is_allowed(f)]

    all_violations: List[Tuple[str, int, str]] = []
    files_with_violations = set()
    for f in targets:
        if not os.path.isfile(f):
            continue
        v = check_file(f)
        if v:
            files_with_violations.add(f)
            all_violations.extend(v)

    for path, line, msg in all_violations:
        print(f"{path}:{line}: {msg}")

    n = len(all_violations)
    nf = len(files_with_violations)
    print(f"lint_ai_smell: {n} warning{'s' if n != 1 else ''} in {nf} file{'s' if nf != 1 else ''}")

    if args.strict and n:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
