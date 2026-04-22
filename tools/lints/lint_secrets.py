#!/usr/bin/env python3
"""
lint_secrets.py
===============

What it checks:
    Common credential patterns in text files. Runs across any text extension
    when passed explicit paths or in --staged mode.

What it allows:
    - Lines with an inline opt-out:
        # repo-mind:allowed-credential-literal
        // repo-mind:allowed-credential-literal
    - Files with names like `*.example`, `*example*.env`, `*.template`.
    - `*.md` files that look like docs (the word "example" or "placeholder"
      appears within 200 characters of the match).
    - Files under `worked/**` (evidence of real codebases).

Rule code:
    E003  potential credential literal.

Behavior:
    Always blocks (exit 1 on any match). No --strict flag.
"""

from __future__ import annotations

import argparse
import fnmatch
import os
import re
import subprocess
import sys
from typing import Iterable, List, Tuple


ALLOWED_PREFIXES = (
    "worked/",
    ".claude/rules/",
    "tools/lints/",
)

RULE_URL = (
    "https://github.com/timolabs-ai/repo-mind/blob/main/"
    ".claude/rules/public-surface.md"
)

ALLOW_COMMENT_MARKERS = (
    "repo-mind:allowed-credential-literal",
)

ALLOW_FILENAME_GLOBS = (
    "*.example",
    "*example*.env",
    "*.template",
)

# Text-ish extensions we'll scan by default.
TEXT_EXTS = (
    ".md", ".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".htm",
    ".yaml", ".yml", ".json", ".toml", ".ini", ".cfg", ".conf",
    ".env", ".sh", ".bash", ".zsh", ".rb", ".go", ".rs", ".java",
    ".c", ".cc", ".cpp", ".h", ".hpp", ".txt", ".example", ".template",
)


# (name, compiled-regex, flags description)
PATTERNS = [
    ("env-constant", re.compile(
        r"DEFAULT_ENCRYPTION_KEY|PRIVATE_KEY\s*=|AWS_SECRET|AWS_ACCESS_KEY_ID",
        re.IGNORECASE,
    )),
    ("api-key-assignment", re.compile(
        r"api[_-]?key\s*=\s*[\"'][A-Za-z0-9_\-]{16,}[\"']",
        re.IGNORECASE,
    )),
    ("password-assignment", re.compile(
        r"password\s*=\s*[\"'][^\"']{6,}[\"']",
        re.IGNORECASE,
    )),
    ("pem-block", re.compile(
        r"-----BEGIN (RSA |DSA |EC |OPENSSH |PGP )?PRIVATE KEY-----",
    )),
    ("token-assignment", re.compile(
        r"token\s*=\s*[\"'][A-Za-z0-9_\-]{20,}[\"']",
        re.IGNORECASE,
    )),
    ("openai-key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("slack-token", re.compile(r"xox[abp]-[A-Za-z0-9\-]+")),
    ("github-pat", re.compile(r"ghp_[A-Za-z0-9]{36}")),
]


def staged_files(exts: Iterable[str]) -> List[str]:
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
        capture_output=True,
        text=True,
        check=False,
    )
    exts = tuple(exts)
    return [f for f in out.stdout.splitlines() if f.endswith(exts)]


def is_prefix_allowed(path: str) -> bool:
    normalized = path.replace("\\", "/")
    return any(normalized.startswith(p) for p in ALLOWED_PREFIXES)


def filename_allowed(path: str) -> bool:
    base = os.path.basename(path)
    return any(fnmatch.fnmatch(base, pat) for pat in ALLOW_FILENAME_GLOBS)


def line_has_inline_opt_out(line: str) -> bool:
    return any(marker in line for marker in ALLOW_COMMENT_MARKERS)


def md_context_allows(text: str, match_start: int) -> bool:
    lo = max(0, match_start - 200)
    hi = min(len(text), match_start + 200)
    ctx = text[lo:hi].lower()
    return ("example" in ctx) or ("placeholder" in ctx)


def redact(s: str, keep: int = 40) -> str:
    s = s.replace("\n", " ")
    if len(s) <= keep:
        return s
    return s[:keep] + "..."


def check_file(path: str) -> List[Tuple[str, int, str]]:
    violations: List[Tuple[str, int, str]] = []
    if filename_allowed(path):
        return violations
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError as exc:
        print(f"{path}:0: E003 could not read file ({exc})", file=sys.stderr)
        return violations

    is_md = path.endswith(".md")
    lines = text.splitlines()

    # Build index: char offset -> line number
    line_starts = [0]
    for line in lines:
        line_starts.append(line_starts[-1] + len(line) + 1)  # +1 for newline

    def offset_to_line(off: int) -> int:
        # Binary search
        lo, hi = 0, len(line_starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if line_starts[mid] <= off:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1  # 1-indexed

    for _name, rx in PATTERNS:
        for m in rx.finditer(text):
            lineno = offset_to_line(m.start())
            line_txt = lines[lineno - 1] if 0 <= lineno - 1 < len(lines) else ""
            if line_has_inline_opt_out(line_txt):
                continue
            if is_md and md_context_allows(text, m.start()):
                continue
            snippet = redact(m.group(0))
            violations.append(
                (path, lineno, f"E003 potential credential pattern — {snippet} — See: {RULE_URL}#E003")
            )
    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint: credential-literal detector.")
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args()

    if args.staged:
        targets = staged_files(TEXT_EXTS)
    elif args.files:
        targets = list(args.files)
    else:
        # With no args, default to checking staged files (safe fallback).
        targets = staged_files(TEXT_EXTS)

    targets = [f for f in targets if not is_prefix_allowed(f)]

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
    print(f"lint_secrets: {n} violation{'s' if n != 1 else ''} in {nf} file{'s' if nf != 1 else ''}")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
