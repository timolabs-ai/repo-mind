#!/usr/bin/env python3
"""
lint_no_claude_coauthor.py
==========================

What it checks:
    Commit message files for Claude-attribution footers. Wired up as the
    `commit-msg` git hook (which is passed the commit-message filepath as
    its first argument).

What it allows:
    Nothing. If Claude is mentioned in the committer footer, the commit
    is rejected.

CLI contract:
    - One positional arg = path to commit message file (pre-commit / git
      hook usage).
    - With `--staged` and no message file: exits 0 (no commit message to
      check — this script is commit-msg-only).
    - With no args and no `--staged`: exits 0.

Rule code:
    E005  Claude co-author footer not allowed.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from typing import List, Tuple


RULE_URL = (
    "https://github.com/timolabs-ai/repo-mind/blob/main/"
    ".claude/rules/commit-conventions.md"
)


BLOCKED_PATTERNS = [
    re.compile(r"Co-Authored-By:\s*Claude", re.IGNORECASE),
    re.compile(r"Co-authored-by:\s*Claude", re.IGNORECASE),
    re.compile(r"Generated with Claude Code", re.IGNORECASE),
    re.compile(r"Generated with \[?Claude", re.IGNORECASE),
]


def check_file(path: str) -> List[Tuple[str, int, str]]:
    violations: List[Tuple[str, int, str]] = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
    except OSError as exc:
        print(f"{path}:0: E005 could not read commit-msg file ({exc})", file=sys.stderr)
        return violations

    for lineno, line in enumerate(lines, start=1):
        for rx in BLOCKED_PATTERNS:
            if rx.search(line):
                violations.append(
                    (path, lineno, f"E005 Claude co-author footer not allowed; remove and retry — See: {RULE_URL}#E005")
                )
                break
    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint: no Claude coauthor in commit messages.")
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()

    # With --staged and no explicit file, there's no commit message to check.
    if args.staged and not args.files:
        print("lint_no_claude_coauthor: 0 violations in 0 files")
        return 0

    if not args.files:
        print("lint_no_claude_coauthor: 0 violations in 0 files")
        return 0

    all_violations: List[Tuple[str, int, str]] = []
    files_with_violations = set()
    for f in args.files:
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
    print(f"lint_no_claude_coauthor: {n} violation{'s' if n != 1 else ''} in {nf} file{'s' if nf != 1 else ''}")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
