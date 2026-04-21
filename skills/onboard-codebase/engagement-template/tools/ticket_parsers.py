#!/usr/bin/env python3
"""ticket_parsers.py — Backend-agnostic parsers for tickets, memory, and decisions.

Pure functions (no network, no side effects except file reads) shared by every sync
backend (Airtable, Linear, ...). The parsers produce dicts with a stable neutral key
shape; each sync backend maps those keys onto its own target schema.

Also exposes a `validate` CLI used by the pre-commit hook to confirm every staged
ticket/memory/decision file parses cleanly before the commit is allowed to land.

Usage:
    python3 ticket_parsers.py validate            # validate all engagement files
    python3 ticket_parsers.py validate <path>...  # validate specific files
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path
from typing import Any

# ─── Paths ──────────────────────────────────────────────────────────────────────
ENGAGEMENT_ROOT = Path(__file__).resolve().parent.parent
TICKETS_DIR = ENGAGEMENT_ROOT / "tickets"
MEMORY_DIR = ENGAGEMENT_ROOT / "memory"
DECISIONS_DIR = ENGAGEMENT_ROOT / "tickets" / "decisions"


# ─── Enum vocabularies (shared across backends) ─────────────────────────────────
TICKET_TYPES = [
    "bug", "finding", "refactor", "factory-delta",
    "skill-delta", "learning", "observation", "question",
]
TICKET_SEVERITIES = ["critical", "high", "medium", "low"]
TICKET_STATUSES = ["triage", "ready", "in-progress", "in-review", "resolved", "closed"]

MEMORY_TYPES = ["user", "feedback", "project", "reference"]
MEMORY_SCOPES = ["engagement", "global"]

DECISION_ASKERS = ["phase-1-session", "infra-session", "manual", "other"]
DECISION_URGENCIES = ["blocking", "soon", "whenever"]

# Seed tags — initial multi-select options for the Tickets system. Sync backends
# can either pre-create these or let them be created on first use.
TICKET_TAG_SEEDS = [
    "multi-tenant", "hibernate", "thread-safety", "java-21", "dao", "spring",
    "reflection", "dead-code", "migration", "factory", "skill", "documentation",
    "interview", "onboard-codebase", "finding", "copy-paste-bug", "distrFilter",
    "runtime-invisible", "hibernate-6", "slave", "runtime-bug", "partial-modernization",
    "report-dao", "thread-local", "memory-leak", "cross-request-leak", "data-leak",
    "architecture", "code-duplication", "hand-maintained", "F1", "F2", "F3", "F4",
    "F5", "F6", "F7", "R1", "R4", "R5", "interceptor", "defense-in-depth",
    "leaky-abstraction", "hardcoded-entity", "claim-settlement", "vestigial",
    "two-generations", "background", "god-service", "long-term", "recommendation",
    "deferred", "bug-classification", "slave-dao", "query-list", "cleanup",
    "severity-calibration", "dao-recommendation", "architectural-intent",
    "recommendation-gating", "consolidation", "orphan-code", "ordering-contradiction",
    "mcp-tool-schema", "repomix", "version-skew", "workflow", "check-2", "triage",
    "cluster-sanity", "javalens", "mcp-tools", "tool-search", "setting-b",
    "orientation", "cluster-dependent", "build-llm-wiki", "invocation-modes",
    "recommendations-framing", "oss", "benchmarking", "frontmatter", "start-phase-1",
    "read-list", "merge-artifact", "suspicious-pattern", "needs-triage",
    "discussion-footnote", "scheme", "orphan-check",
]

MEMORY_TAG_SEEDS = ["factory", "feedback", "engagement", "tools", "workflow", "project"]


# ─── Regex ──────────────────────────────────────────────────────────────────────
_META_ROW_RE = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*$", re.MULTILINE)
_H1_RE = re.compile(r"^#\s+(\S+):\s*(.+?)\s*$", re.MULTILINE)
_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
_SECTION_RE_TMPL = r"^##\s+{heading}\s*$\n(.*?)(?=^##\s+|\Z)"


# ─── Helpers ────────────────────────────────────────────────────────────────────
def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())


def _parse_meta_table(text: str) -> dict[str, str]:
    """Parse the Field|Value table at the top of a ticket file.

    Skips the header row ('Field|Value') and the separator row ('---|---').
    """
    meta: dict[str, str] = {}
    for m in _META_ROW_RE.finditer(text):
        key = m.group(1).strip()
        val = m.group(2).strip()
        if not key or key in ("Field", "---"):
            continue
        if key.startswith("---") or val.startswith("---"):
            continue
        meta[key] = val
    return meta


def _extract_section(text: str, heading: str) -> str:
    pattern = _SECTION_RE_TMPL.format(heading=re.escape(heading))
    m = re.search(pattern, text, re.MULTILINE | re.DOTALL)
    return m.group(1).strip() if m else ""


def clip(s: str, limit: int) -> str:
    """Truncate long text with a clear marker. Each sync backend passes its own limit."""
    if len(s) <= limit:
        return s
    return s[: limit - 20] + "\n\n[…truncated…]"


def split_csv(value: str) -> list[str]:
    if not value or value.strip().lower() == "none":
        return []
    return [v.strip() for v in value.split(",") if v.strip()]


def parse_iso_date(value: str) -> str | None:
    """Extract a YYYY-MM-DD date from a value that may have extra text."""
    if not value:
        return None
    m = re.search(r"\d{4}-\d{2}-\d{2}", value)
    return m.group(0) if m else None


def to_iso_datetime(raw: str) -> str | None:
    """Convert 'YYYY-MM-DD HH:MM IST' style strings to ISO-8601 UTC datetime.

    IST → UTC: shift -5h30m. Anything else is trusted as already UTC.
    Used by Airtable, Linear, and any future datetime-aware sync backend.
    """
    if not raw:
        return None
    m = re.search(r"(\d{4}-\d{2}-\d{2})[\sT](\d{2}):(\d{2})(?::(\d{2}))?\s*(\w+)?", raw)
    if not m:
        d = parse_iso_date(raw)
        return f"{d}T00:00:00.000Z" if d else None
    date_part, hh, mm, ss, tz = m.groups()
    ss = ss or "00"
    if (tz or "").upper() == "IST":
        h = int(hh) - 5
        minutes = int(mm) - 30
        if minutes < 0:
            minutes += 60
            h -= 1
        if h < 0:
            h += 24
        hh = f"{h:02d}"
        mm = f"{minutes:02d}"
    return f"{date_part}T{hh}:{mm}:{ss}.000Z"


# ─── Parsers (backend-agnostic; emit neutral dicts) ─────────────────────────────
# Each parser returns a dict keyed with the human-readable field names from the
# markdown. Backends translate to their own schema. The `_clipped` suffix is a
# hint: backends with stricter limits can re-clip at push time.

def parse_ticket(path: Path, *, clip_limit: int = 95_000) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    h1 = _H1_RE.search(text)
    if not h1:
        raise ValueError(f"{path.name}: missing `# ID: Title` heading")
    ticket_id = h1.group(1).strip()
    title = h1.group(2).strip()

    meta = _parse_meta_table(text)

    fields: dict[str, Any] = {
        "Ticket ID": ticket_id,
        "Title": title,
        "Type": meta.get("Type", "observation"),
        "Severity": meta.get("Severity", "medium"),
        "Status": meta.get("Status", "triage"),
        "Source": meta.get("Source", ""),
        "Origin": meta.get("Origin", ""),
        "Created": parse_iso_date(meta.get("Created", "")),
        "Tags": split_csv(meta.get("Tags", "")),
        "Linked": meta.get("Linked", ""),
        "Problem": clip(_extract_section(text, "Problem"), clip_limit),
        "Evidence": clip(_extract_section(text, "Evidence"), clip_limit),
        "Proposed Solution": clip(_extract_section(text, "Proposed Solution"), clip_limit),
        "Acceptance Criteria": clip(_extract_section(text, "Acceptance Criteria"), clip_limit),
        "Dependencies": clip(_extract_section(text, "Dependencies"), clip_limit),
        "Markdown Path": f"file://{path.resolve()}",
        "Last Synced": now_iso(),
    }
    return fields


def parse_memory(path: Path, *, clip_limit: int = 95_000) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    fm_match = _FRONTMATTER_RE.match(text)
    if not fm_match:
        raise ValueError(f"{path.name}: missing YAML frontmatter")
    fm_raw = fm_match.group(1)
    body = text[fm_match.end():].strip()

    fm: dict[str, str] = {}
    for line in fm_raw.splitlines():
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")

    fields: dict[str, Any] = {
        "Memory Name": fm.get("name", path.stem),
        "Description": fm.get("description", ""),
        "Type": fm.get("type", "project"),
        "Scope": fm.get("scope", "engagement"),
        "Body": clip(body, clip_limit),
        "Tags": split_csv(fm.get("tags", "")),
        "Markdown Path": f"file://{path.resolve()}",
        "Created": parse_iso_date(fm.get("created", "")) or time.strftime("%Y-%m-%d", time.gmtime(path.stat().st_mtime)),
        "Last Synced": now_iso(),
    }
    return fields


def parse_decision(path: Path, *, clip_limit: int = 95_000) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    meta = _parse_meta_table(text)
    h1 = _H1_RE.search(text)
    if not h1:
        raise ValueError(f"{path.name}: missing `# Q-...: Title` heading")

    question_id = h1.group(1).strip()

    asked_at_raw = meta.get("Asked at", "")
    answered_at_raw = meta.get("Answered at", "")

    fields: dict[str, Any] = {
        "Question ID": question_id,
        "Asker": meta.get("Asker", "manual"),
        "Asked at": to_iso_datetime(asked_at_raw),
        "Question": clip(_extract_section(text, "Question"), clip_limit),
        "Options": clip(_extract_section(text, "Options presented") or _extract_section(text, "Options"), clip_limit),
        "Recommendation": clip(_extract_section(text, "Recommendation"), clip_limit),
        "Urgency": meta.get("Urgency", "soon"),
        "Answer": clip(_extract_section(text, "Answer"), clip_limit),
        "Answered at": to_iso_datetime(answered_at_raw),
        "Answered by": meta.get("Answered by", ""),
        "Source file": meta.get("Source file", ""),
    }
    return fields


# ─── File discovery ─────────────────────────────────────────────────────────────
def find_ticket_files() -> list[Path]:
    out: list[Path] = []
    for sub in ("open", "triage", "resolved"):
        for p in sorted((TICKETS_DIR / sub).glob("*.md")):
            if p.name in ("TEMPLATE.md", ".gitkeep"):
                continue
            out.append(p)
    return out


def find_memory_files() -> list[Path]:
    out: list[Path] = []
    for p in sorted(MEMORY_DIR.glob("*.md")):
        if p.name in ("README.md", "TEMPLATE.md", "MEMORY.md"):
            continue
        out.append(p)
    return out


def find_decision_files() -> list[Path]:
    return sorted(DECISIONS_DIR.glob("Q-*.md"))


# ─── CLI: validate ──────────────────────────────────────────────────────────────
def _validate_one(path: Path) -> tuple[bool, str]:
    """Run the appropriate parser for `path` and return (ok, message)."""
    try:
        rel = path.resolve()
        # Discover the engagement root from the file path itself (decouples from
        # this file's ENGAGEMENT_ROOT — lets us validate files across engagements
        # if needed).
        if "tickets/decisions" in rel.as_posix():
            parse_decision(path)
            return True, f"decision {path.name} ok"
        if "memory/" in rel.as_posix() and path.name not in ("README.md", "TEMPLATE.md", "MEMORY.md"):
            parse_memory(path)
            return True, f"memory {path.name} ok"
        if "tickets/" in rel.as_posix() and path.name not in ("TEMPLATE.md",):
            parse_ticket(path)
            return True, f"ticket {path.name} ok"
        return True, f"{path.name} skipped (not a recognized type)"
    except Exception as e:  # noqa: BLE001
        return False, f"{path.name}: {e}"


def cmd_validate(paths: list[Path]) -> int:
    """Validate a list of paths. If paths is empty, validate all engagement files."""
    if not paths:
        paths = find_ticket_files() + find_memory_files() + find_decision_files()

    errors = 0
    for p in paths:
        ok, msg = _validate_one(p)
        if ok:
            pass  # silent success keeps pre-commit output quiet
        else:
            print(f"  ✗ {msg}", file=sys.stderr)
            errors += 1

    if errors:
        print(f"  ⚠  {errors} parse error(s)", file=sys.stderr)
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["validate"], help="validate = parse all or listed files")
    parser.add_argument("paths", nargs="*", type=Path, help="files to validate (empty = all)")
    args = parser.parse_args()

    if args.command == "validate":
        return cmd_validate(args.paths)
    return 0


if __name__ == "__main__":
    sys.exit(main())
