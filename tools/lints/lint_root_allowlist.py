#!/usr/bin/env python3
"""
lint_root_allowlist.py
======================

What it checks:
    Markdown files at repo root. Only an allowlisted set is permitted to
    live there. New docs must go into a subdirectory (e.g. `docs/`,
    `worked/`, `internal/`).

What it allows:
    These exact filenames at root:
        README.md, ARCHITECTURE.md, GETTING_STARTED.md, ROADMAP.md,
        PLAN.md, TODO.md, log.md, CLAUDE.md, CONTRIBUTING.md

Rule code:
    E004  root markdown not in allowlist.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from typing import Iterable, List, Tuple


RULE_URL = (
    "https://github.com/timolabs-ai/repo-mind/blob/main/"
    ".claude/rules/docs-sync.md"
)


ALLOWLIST = {
    "README.md",
    "ARCHITECTURE.md",
    "GETTING_STARTED.md",
    "ROADMAP.md",
    "PLAN.md",
    "TODO.md",
    "log.md",
    "CLAUDE.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
}


def staged_files(exts: Iterable[str]) -> List[str]:
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
        capture_output=True,
        text=True,
        check=False,
    )
    exts = tuple(exts)
    return [f for f in out.stdout.splitlines() if f.endswith(exts)]


def root_markdown_files(root: str = ".") -> List[str]:
    out: List[str] = []
    for entry in os.listdir(root):
        full = os.path.join(root, entry)
        if os.path.isfile(full) and entry.endswith(".md"):
            out.append(entry)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint: root markdown allowlist.")
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()

    if args.staged:
        # Only root-level staged .md files (no `/` in path).
        targets = [f for f in staged_files([".md"]) if "/" not in f]
    elif args.files:
        targets = [f for f in args.files if f.endswith(".md") and "/" not in f]
    else:
        targets = root_markdown_files(".")

    violations: List[Tuple[str, int, str]] = []
    files_with_violations = set()
    for f in targets:
        base = os.path.basename(f)
        if base not in ALLOWLIST:
            violations.append((f, 0, f"E004 root markdown not in allowlist — See: {RULE_URL}#E004"))
            files_with_violations.add(f)

    for path, line, msg in violations:
        print(f"{path}:{line}: {msg}")

    n = len(violations)
    nf = len(files_with_violations)
    print(f"lint_root_allowlist: {n} violation{'s' if n != 1 else ''} in {nf} file{'s' if nf != 1 else ''}")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
