#!/usr/bin/env python3
"""
lint_marketing_smell.py
=======================

What it checks:
    Known marketing / AI-slop words in *.md, *.py docstrings, *.js comments,
    and *.html files.

What it allows:
    - Content inside fenced code blocks (```) — those are code, not prose.
    - Files under `worked/**` and `case-studies/**` (external material).
    - The word `leverage` when it's a noun ("financial leverage"). Only flag
      when preceded by "we", "to", "can", or "will".
    - The word `unlock` only when used metaphorically; `unlock a file` is fine.
      Heuristic: flag `unlock` when it is NOT immediately followed by words
      like "a file", "the door", "device", "account".

Rule code:
    E002  marketing-smell word found in prose/doc/comment.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from typing import Iterable, List, Tuple


# Simple whole-word matches, case-insensitive.
SIMPLE_BLOCKED = [
    "cockpit",
    "synergy",
    "seamlessly",
    "delightful",
    "unleash",
    "revolutionize",
    "effortlessly",
    "cutting-edge",
    "best-in-class",
    "game-changing",
    "robust",
    "empower",
    "elevate",
    "supercharge",
    "wondrous",
    "magical",
]

# `leverage` only flagged when used as a verb.
LEVERAGE_VERB_RE = re.compile(
    r"\b(we|to|can|will)\s+leverage\b",
    re.IGNORECASE,
)

# `unlock` flagged when metaphor — i.e. NOT followed by one of these nouns.
UNLOCK_METAPHOR_RE = re.compile(r"\bunlock\b", re.IGNORECASE)
UNLOCK_LITERAL_NOUNS = {
    "a", "the", "file", "files", "door", "doors", "device", "devices",
    "account", "accounts", "phone", "phones", "screen", "lock",
}

ALLOWED_PREFIXES = (
    "worked/",
    "case-studies/",
    ".claude/rules/",
    "tools/lints/",
    "log.md",
    "TODO.md",
    "presentations/",
    "internal/",
)

CHECK_EXTS = (".md", ".py", ".js", ".html", ".htm")


RULE_URL = (
    "https://github.com/timolabs-ai/repo-mind/blob/main/"
    ".claude/rules/voice-and-prose.md"
)


def staged_files(exts: Iterable[str]) -> List[str]:
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
        capture_output=True,
        text=True,
        check=False,
    )
    exts = tuple(exts)
    return [f for f in out.stdout.splitlines() if f.endswith(exts)]


def all_files(root: str, exts: Iterable[str]) -> List[str]:
    collected: List[str] = []
    exts = tuple(exts)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in filenames:
            if fn.endswith(exts):
                collected.append(os.path.relpath(os.path.join(dirpath, fn), root))
    return collected


def is_allowed(path: str) -> bool:
    normalized = path.replace("\\", "/")
    return any(normalized.startswith(p) for p in ALLOWED_PREFIXES)


def build_simple_word_regex(words: List[str]) -> re.Pattern:
    # Words may contain '-', which is a word char in some contexts. Escape.
    escaped = [re.escape(w) for w in words]
    # Use lookarounds so hyphenated/plain words match as standalone tokens.
    pattern = r"(?<![A-Za-z0-9])(" + "|".join(escaped) + r")(?![A-Za-z0-9])"
    return re.compile(pattern, re.IGNORECASE)


SIMPLE_RE = build_simple_word_regex(SIMPLE_BLOCKED)


def unlock_is_metaphor(line: str, start: int, end: int) -> bool:
    tail = line[end:].lstrip()
    # Grab the next whitespace-delimited word-ish token.
    m = re.match(r"([A-Za-z][A-Za-z0-9_-]*)", tail)
    if not m:
        # End of line or punctuation — likely metaphor ("unlock.")
        return True
    next_word = m.group(1).lower()
    if next_word in UNLOCK_LITERAL_NOUNS:
        return False
    return True


def context_snippet(line: str, start: int, end: int, width: int = 40) -> str:
    lo = max(0, start - width // 2)
    hi = min(len(line), end + width // 2)
    snippet = line[lo:hi].rstrip("\n")
    return snippet


def check_file(path: str) -> List[Tuple[str, int, str]]:
    violations: List[Tuple[str, int, str]] = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
    except OSError as exc:
        print(f"{path}:0: E002 could not read file ({exc})", file=sys.stderr)
        return violations

    in_fence = False
    for lineno, line in enumerate(lines, start=1):
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        # Simple blocked words.
        for m in SIMPLE_RE.finditer(line):
            word = m.group(0)
            snip = context_snippet(line, m.start(), m.end())
            violations.append(
                (path, lineno, f"E002 marketing-smell word {word!r} — {snip!r} — See: {RULE_URL}#E002")
            )

        # leverage as verb
        for m in LEVERAGE_VERB_RE.finditer(line):
            snip = context_snippet(line, m.start(), m.end())
            violations.append(
                (path, lineno, f"E002 marketing-smell verb 'leverage' — {snip!r} — See: {RULE_URL}#E002")
            )

        # unlock as metaphor
        for m in UNLOCK_METAPHOR_RE.finditer(line):
            if unlock_is_metaphor(line, m.start(), m.end()):
                snip = context_snippet(line, m.start(), m.end())
                violations.append(
                    (path, lineno, f"E002 marketing-smell 'unlock' (metaphor) — {snip!r} — See: {RULE_URL}#E002")
                )

    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint: no marketing-smell words.")
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()

    if args.staged:
        targets = staged_files(CHECK_EXTS)
    elif args.files:
        targets = [f for f in args.files if f.endswith(CHECK_EXTS)]
    else:
        targets = all_files(".", CHECK_EXTS)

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
    print(f"lint_marketing_smell: {n} violation{'s' if n != 1 else ''} in {nf} file{'s' if nf != 1 else ''}")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
