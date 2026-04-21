#!/usr/bin/env python3
"""
lint-anchors.py — Validate Obsidian wikilinks in a paper folder.

Parses every [[file#anchor]], [[file]], and [[#anchor]] wikilink in the
target markdown files, resolves the destination file (adjacent, parent,
or recursive search from paper root), and verifies anchors correspond
to a heading slug in the destination file.

Wikilinks inside fenced code blocks and inline code spans (`` `[[x]]` ``)
are ignored — they're examples, not links.

Addresses POSTMORTEM delta #7 from wiki-experiment-vanna (broken wikilink
in 08-references → CLAUDE#curation-rules-for-raw that Obsidian only
surfaced at click time).

Usage:
    python3 lint-anchors.py <paper-folder-or-file>

Exit codes:
    0 — all wikilinks resolve
    1 — one or more unresolved (hard error)
    2 — usage error
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def slugify(heading: str) -> str:
    """Obsidian-style heading slug: strip leading #, lowercase, normalize
    section-number punctuation and path separators to hyphens, drop other
    non-word/non-space/non-hyphen chars, collapse runs.

    Dots and slashes are treated as word separators because authors write
    anchors like `1-4-scope` for headings like "1.4 Scope", and
    `4.3-src-vanna-loc-breakdown` for headings like "4.3 src/vanna/ LOC
    breakdown". Both should resolve.
    """
    s = re.sub(r"^#+\s*", "", heading.strip()).lower()
    s = re.sub(r"[./]", "-", s)
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s-]+", "-", s)
    return s.strip("-")


def extract_heading_slugs(md_path: Path) -> set[str]:
    try:
        text = md_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return set()
    slugs: set[str] = set()
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if m:
            slugs.add(slugify(m.group(2)))
    return slugs


def strip_code(text: str) -> str:
    """Blank out fenced code blocks and inline code spans (preserving offsets)."""
    text = re.sub(
        r"```.*?```",
        lambda m: " " * len(m.group(0)),
        text,
        flags=re.DOTALL,
    )
    text = re.sub(r"`[^`\n]*`", lambda m: " " * len(m.group(0)), text)
    return text


def resolve_target(
    target: str,
    source_file: Path,
    paper_root: Path,
) -> Path | None:
    """Find a .md file matching the wikilink target.

    Handles:
      - [[#anchor]]                       → self-reference
      - [[../relative/path.md]]           → filesystem-relative to source file
      - [[file]] / [[file.md]]            → Obsidian shortest-path: adjacent,
                                             then paper root, then recursive.
    """
    if not target:
        return source_file  # [[#anchor]] → self

    # Relative path (out-of-vault or cross-paper reference)
    if target.startswith("../") or target.startswith("./"):
        base = source_file.parent
        candidates = [target] if target.endswith(".md") else [target, f"{target}.md"]
        for cand in candidates:
            p = (base / cand).resolve()
            if p.is_file():
                return p
        return None

    candidates = [target] if target.endswith(".md") else [target, f"{target}.md"]
    # Adjacent first (same folder), then paper root
    for d in (source_file.parent, paper_root):
        for cand in candidates:
            p = d / cand
            if p.is_file():
                return p.resolve()
    # Recursive fallback within paper root (Obsidian shortest-path)
    for cand in candidates:
        name = Path(cand).name
        for p in paper_root.rglob(name):
            if p.is_file():
                return p.resolve()
    return None


def anchor_matches(anchor_slug: str, heading_slugs: set[str]) -> bool:
    """Match an anchor slug against the set of heading slugs.

    Strategy:
      1. Exact match: `f1` == `f1`
      2. Prefix match: `f1` matches any heading slug starting with `f1-`
         (handles the Obsidian convention of short anchors like `[[file#F1]]`
         pointing at long headings like `## F1 — The Agent is a ...`)
    """
    if not anchor_slug:
        return True  # [[file#]] with empty anchor — tolerate
    if anchor_slug in heading_slugs:
        return True
    prefix = f"{anchor_slug}-"
    return any(s.startswith(prefix) for s in heading_slugs)


def lint_file(md_path: Path, paper_root: Path, errors: list[str]) -> int:
    try:
        text = md_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return 0
    scanned = strip_code(text)
    link_count = 0
    for m in WIKILINK_RE.finditer(scanned):
        raw = m.group(1)
        # [[target|alias]] → drop alias
        link_target = raw.split("|", 1)[0].strip()
        if "#" in link_target:
            target, anchor = link_target.split("#", 1)
        else:
            target, anchor = link_target, None
        link_count += 1
        resolved = resolve_target(target, md_path, paper_root)
        if resolved is None:
            errors.append(
                f"{md_path.name}: [[{raw}]] → no file `{target}` or `{target}.md` "
                f"found adjacent to {md_path.name} or under {paper_root.name}/"
            )
            continue
        if anchor:
            slugs = extract_heading_slugs(resolved)
            if not anchor_matches(slugify(anchor), slugs):
                errors.append(
                    f"{md_path.name}: [[{raw}]] → `{resolved.name}` has no heading "
                    f"matching slug `{slugify(anchor)}` (tried exact + prefix match)"
                )
    return link_count


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <paper-folder-or-file>", file=sys.stderr)
        return 2
    target = Path(sys.argv[1]).resolve()
    if not target.exists():
        print(f"No such path: {target}", file=sys.stderr)
        return 2

    if target.is_file():
        md_files = [target]
        paper_root = target.parent
    else:
        md_files = sorted(target.rglob("*.md"))
        paper_root = target

    if not md_files:
        print(f"No markdown files found under {paper_root}")
        return 0

    errors: list[str] = []
    total_links = 0
    for md in md_files:
        total_links += lint_file(md, paper_root, errors)

    print(
        f"Scanned {len(md_files)} file(s), {total_links} wikilink(s) under "
        f"{paper_root.name}/"
    )
    if errors:
        print(f"\n✗ {len(errors)} unresolved:")
        for e in errors:
            print(f"  {e}")
        return 1
    print("✓ all wikilinks resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
