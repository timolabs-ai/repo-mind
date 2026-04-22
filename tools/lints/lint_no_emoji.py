#!/usr/bin/env python3
"""
lint_no_emoji.py
================

What it checks:
    Unicode emoji characters inside *.md files anywhere in the repo.

What it allows:
    - SVG badges embedded in markdown (they are image URLs, not emoji chars).
    - Files under `worked/**` (worked examples are immutable evidence).
    - Files under `.claude/**` and `.githooks/**` (internal tooling).
    - Non-`.md` files (scripts, configs).

Rule code:
    E001  emoji found in markdown prose.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import unicodedata
from typing import Iterable, List, Tuple


EMOJI_RANGES = (
    (0x1F300, 0x1FAFF),
    (0x2600, 0x27BF),
    (0x1F000, 0x1F02F),
)

# Box Drawing block — ASCII tree art, tables, etc. Never emoji.
BOX_DRAWING_RANGE = (0x2500, 0x257F)

ZWJ = 0x200D
VARIATION_SELECTOR_16 = 0xFE0F

ALLOWED_PREFIXES = (
    "worked/",
    ".claude/",
    ".githooks/",
)

RULE_URL = (
    "https://github.com/timolabs-ai/repo-mind/blob/main/"
    ".claude/rules/voice-and-prose.md#E001"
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


def all_markdown_files(root: str = ".") -> List[str]:
    collected: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        # Skip .git
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in filenames:
            if fn.endswith(".md"):
                # Make relative to root
                path = os.path.relpath(os.path.join(dirpath, fn), root)
                collected.append(path)
    return collected


def is_allowed(path: str) -> bool:
    normalized = path.replace("\\", "/")
    return any(normalized.startswith(p) for p in ALLOWED_PREFIXES)


def is_emoji_char(ch: str) -> bool:
    cp = ord(ch)
    if cp == ZWJ or cp == VARIATION_SELECTOR_16:
        return False  # joiners aren't emoji on their own
    # Box Drawing characters are text-layout, never emoji.
    if BOX_DRAWING_RANGE[0] <= cp <= BOX_DRAWING_RANGE[1]:
        return False
    for lo, hi in EMOJI_RANGES:
        if lo <= cp <= hi:
            return True
    try:
        cat = unicodedata.category(ch)
    except ValueError:
        return False
    if cat == "So":
        return True
    return False


def check_file(path: str) -> List[Tuple[str, int, str]]:
    violations: List[Tuple[str, int, str]] = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            in_fence = False
            for lineno, line in enumerate(fh, start=1):
                # Fenced code block state machine: the ``` line itself is
                # the boundary; content between fences is skipped.
                if line.lstrip().startswith("```"):
                    in_fence = not in_fence
                    continue
                if in_fence:
                    continue
                for ch in line:
                    if is_emoji_char(ch):
                        msg = (
                            f"E001 emoji character {ch!r} (U+{ord(ch):04X}) "
                            f"in markdown prose — See: {RULE_URL}"
                        )
                        violations.append((path, lineno, msg))
                        break  # one violation per line is enough
    except OSError as exc:
        print(f"{path}:0: E001 could not read file ({exc})", file=sys.stderr)
    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint: no emoji in markdown.")
    parser.add_argument("--staged", action="store_true", help="Check git-staged files only.")
    parser.add_argument("files", nargs="*", help="Explicit files to check.")
    args = parser.parse_args()

    if args.staged:
        targets = staged_files([".md"])
    elif args.files:
        targets = [f for f in args.files if f.endswith(".md")]
    else:
        targets = all_markdown_files(".")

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
    print(f"lint_no_emoji: {n} violation{'s' if n != 1 else ''} in {nf} file{'s' if nf != 1 else ''}")

    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
