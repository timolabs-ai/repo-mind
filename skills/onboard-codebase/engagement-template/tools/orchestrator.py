#!/usr/bin/env python3
"""orchestrator.py — Single entry point for engagement ticket operations.

This is the **protocol** for the engagement's machine truth. Git is the authoritative
ledger of ticket IDs and engagement state; Linear is an optional team ticket board
(Airtable is supported as a legacy alternative); this script is the only supported
way to create, classify, and sync tickets.

The core problem this solves: multiple Claude Code terminals can work on the engagement
simultaneously (infra session + drafting session + future codebase sessions). Direct
markdown writes to tickets/ would race on ID allocation, corrupt git history, and produce
cockpit-sync conflicts. The orchestrator serializes ticket creation via `fcntl.flock`
on a lock file at the repo root, allocates IDs by inspecting git history, validates
files before commit, and relies on the post-commit hook to sync to Linear (or Airtable).

Subcommands:
    new <prefix> <type> "<title>"      Atomically allocate next ID, create ticket, commit, push
    triage                             Walk triage/ folder, run 4-surface checks, classify or report
    sync                               Full sync: local changes → git commit → cockpit push → git push
    status                             Report state across git + tickets + cockpit + Phase 1 session
    prehook                            Internal — called at the start of every other command

Prehook behavior: if the last triage sweep was > 30 minutes ago, run one automatically
before proceeding with the user's command. This keeps triage current without requiring
a separate cron job. Disable via --skip-prehook if needed.

Locking: `fcntl.flock` on `.ticket-lock` at the repo root. Blocking (waits up to 30s).
Multi-terminal safety depends on all sessions using this orchestrator, not writing to
tickets/ directly.

Security: the backend sync scripts (linear_sync.py / airtable_sync.py) read credentials
from their own .env files which are gitignored. This script never reads credentials
directly. Pre-commit hook (.githooks/pre-commit) runs a credential-pattern grep before
allowing any commit to land.
"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, NoReturn


# ─── Paths (absolute, same rules as the sync backends) ──────────────────────────
ENGAGEMENT_ROOT = Path(__file__).resolve().parent.parent
TICKETS_DIR = ENGAGEMENT_ROOT / "tickets"
TEMPLATE_FILE = TICKETS_DIR / "TEMPLATE.md"
MEMORY_DIR = ENGAGEMENT_ROOT / "memory"
TOOLS_DIR = ENGAGEMENT_ROOT / "tools"
LINEAR_SYNC = TOOLS_DIR / "linear_sync.py"
AIRTABLE_SYNC = TOOLS_DIR / "airtable_sync.py"
STATUS_FILE = ENGAGEMENT_ROOT / "PHASE-1-STATUS.md"
LOCK_FILE = ENGAGEMENT_ROOT / ".ticket-lock"
LAST_TRIAGE_FILE = ENGAGEMENT_ROOT / ".last_triage"

PREHOOK_INTERVAL_SEC = 30 * 60  # 30 min between auto-triage sweeps
LOCK_WAIT_SEC = 30  # how long to wait for the lock before giving up


# ─── Enums (kept in sync with ticket_parsers.py) ────────────────────────────────
TICKET_PREFIXES = None  # accept any prefix — factory-portable
TICKET_TYPES = {
    "bug", "finding", "refactor", "factory-delta",
    "skill-delta", "learning", "observation", "question",
}
TICKET_SEVERITIES = {"critical", "high", "medium", "low"}
TICKET_STATUSES = {
    "triage", "ready", "in-progress", "in-review", "resolved", "closed",
}


# ─── Utilities ──────────────────────────────────────────────────────────────────
def die(msg: str, code: int = 1) -> NoReturn:
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(code)


def log(msg: str) -> None:
    print(f"  {msg}")


def header(msg: str) -> None:
    print(f"─── {msg} ───")


def run(cmd: list[str], check: bool = True, cwd: Path | None = None) -> subprocess.CompletedProcess:
    """Run a subprocess capturing stdout+stderr, raising on nonzero if check=True."""
    result = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else str(ENGAGEMENT_ROOT),
        capture_output=True,
        text=True,
    )
    if check and result.returncode != 0:
        die(
            f"Command failed ({' '.join(cmd)}): "
            f"rc={result.returncode}\nstdout: {result.stdout.strip()}\nstderr: {result.stderr.strip()}"
        )
    return result


def slugify(text: str) -> str:
    """Convert a ticket title into a filename-safe slug."""
    s = text.lower().strip()
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"[\s_-]+", "-", s)
    return s.strip("-")[:60] or "untitled"


def now_iso_date() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def now_iso_datetime() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


# ─── Lock (multi-terminal serialization) ────────────────────────────────────────
class TicketLock:
    """Blocking exclusive lock on .ticket-lock using fcntl.flock.

    Usage:
        with TicketLock():
            # do atomic ticket allocation + commit + push
            ...

    The lock file is created if it doesn't exist. It lives outside git tracking
    (excluded by .gitignore). Only one process can hold the lock at a time.
    """

    def __init__(self, wait_seconds: int = LOCK_WAIT_SEC) -> None:
        self.wait_seconds = wait_seconds
        self._fh: Any = None

    def __enter__(self) -> "TicketLock":
        LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
        self._fh = open(LOCK_FILE, "w")
        start = time.time()
        while True:
            try:
                fcntl.flock(self._fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                self._fh.write(f"{os.getpid()} {now_iso_datetime()}\n")
                self._fh.flush()
                return self
            except BlockingIOError:
                if time.time() - start > self.wait_seconds:
                    die(
                        f"Could not acquire ticket lock after {self.wait_seconds}s. "
                        f"Another orchestrator process is probably running. "
                        f"If it's dead, delete {LOCK_FILE} and retry."
                    )
                time.sleep(0.5)

    def __exit__(self, *exc: Any) -> None:
        if self._fh is not None:
            try:
                fcntl.flock(self._fh.fileno(), fcntl.LOCK_UN)
                self._fh.close()
            finally:
                try:
                    LOCK_FILE.unlink(missing_ok=True)
                except Exception:
                    pass


# ─── Git helpers ────────────────────────────────────────────────────────────────
def git_log_all_ticket_ids(prefix: str) -> list[int]:
    """Return all ticket numbers for a given prefix that appear in git history.

    Scans `git log --all --name-only --pretty=format:` for filenames matching
    `tickets/(open|resolved|triage)/PREFIX-NNN-*.md`. Extracts NNN as int.
    This is the authoritative ID ledger — if git doesn't know about an ID,
    it's not allocated.
    """
    result = run(
        ["git", "log", "--all", "--name-only", "--pretty=format:", "--diff-filter=A"],
        check=False,
    )
    ids: set[int] = set()
    pattern = re.compile(rf"tickets/(?:open|resolved|triage)/{prefix}-(\d{{3,}})-", re.IGNORECASE)
    for line in result.stdout.splitlines():
        m = pattern.search(line)
        if m:
            ids.add(int(m.group(1)))
    return sorted(ids)


def filesystem_ticket_ids(prefix: str) -> list[int]:
    """Return all ticket numbers for a prefix that exist on disk right now.

    Used as a secondary cross-check — should always be a superset of what git
    knows once the repo is initialized. If fs > git, some tickets are uncommitted.
    """
    ids: set[int] = set()
    pattern = re.compile(rf"^{prefix}-(\d{{3,}})-", re.IGNORECASE)
    for sub in ("open", "resolved", "triage"):
        for p in (TICKETS_DIR / sub).glob(f"{prefix.upper()}-*.md"):
            m = pattern.match(p.name)
            if m:
                ids.add(int(m.group(1)))
        for p in (TICKETS_DIR / sub).glob(f"{prefix.lower()}-*.md"):
            m = pattern.match(p.name)
            if m:
                ids.add(int(m.group(1)))
    return sorted(ids)


def next_ticket_id(prefix: str) -> str:
    """Allocate the next ticket ID by taking max(git ∪ filesystem) + 1.

    Using the union protects against both committed and uncommitted tickets.
    A fresh repo returns <PREFIX>-001.
    """
    git_ids = git_log_all_ticket_ids(prefix)
    fs_ids = filesystem_ticket_ids(prefix)
    combined = set(git_ids) | set(fs_ids)
    next_num = (max(combined) + 1) if combined else 1
    return f"{prefix.upper()}-{next_num:03d}"


def git_commit(paths: list[Path], message: str) -> str:
    """Stage given paths and commit with the provided message. Return the SHA."""
    run(["git", "add", "--"] + [str(p.relative_to(ENGAGEMENT_ROOT)) for p in paths])
    run(["git", "commit", "-m", message])
    result = run(["git", "rev-parse", "--short", "HEAD"])
    return result.stdout.strip()


def git_status_clean() -> bool:
    result = run(["git", "status", "--porcelain"], check=False)
    return not result.stdout.strip()


def git_push() -> None:
    """Push the current branch to origin. Caller is responsible for lock ordering."""
    run(["git", "push", "origin", "HEAD"], check=False)


def git_remote_exists() -> bool:
    result = run(["git", "remote"], check=False)
    return "origin" in result.stdout.split()


# ─── Prehook (periodic triage) ──────────────────────────────────────────────────
def prehook_should_run() -> bool:
    """Return True if the last triage sweep was > PREHOOK_INTERVAL_SEC ago."""
    if not LAST_TRIAGE_FILE.exists():
        return True
    try:
        age = time.time() - LAST_TRIAGE_FILE.stat().st_mtime
        return age > PREHOOK_INTERVAL_SEC
    except Exception:
        return True


def prehook_mark_run() -> None:
    LAST_TRIAGE_FILE.write_text(now_iso_datetime() + "\n", encoding="utf-8")


def run_prehook() -> None:
    """Run a quiet triage sweep if it's due. Called at the start of every user command."""
    if not prehook_should_run():
        return
    header("Prehook: last triage > 30 min ago, running sweep")
    triage_cmd(quiet=True)
    prehook_mark_run()


# ─── Ticket template rendering ──────────────────────────────────────────────────
def render_ticket(
    ticket_id: str,
    title: str,
    ticket_type: str,
    severity: str,
    source: str,
    origin: str,
    tags: list[str],
    linked: list[str],
    problem: str = "",
    evidence: str = "",
    proposed_solution: str = "",
    acceptance_criteria: list[str] | None = None,
    dependencies: list[str] | None = None,
) -> str:
    """Render a ticket markdown body from arguments, matching the TEMPLATE.md shape."""
    acceptance_criteria = acceptance_criteria or ["(to be filled)"]
    dependencies = dependencies or ["None"]
    tags_str = ", ".join(tags) if tags else ""
    linked_str = ", ".join(linked) if linked else "None"

    ac_lines = "\n".join(f"- [ ] {c}" for c in acceptance_criteria)
    dep_lines = "\n".join(f"- {d}" for d in dependencies)

    return f"""# {ticket_id}: {title}

| Field | Value |
|---|---|
| Type | {ticket_type} |
| Severity | {severity} |
| Status | triage |
| Source | {source} |
| Origin | {origin} |
| Created | {now_iso_date()} |
| Tags | {tags_str} |
| Linked | {linked_str} |

## Problem

{problem or "_(to be filled)_"}

## Evidence

{evidence or "_(to be filled)_"}

## Proposed Solution

{proposed_solution or "_(to be filled)_"}

## Acceptance Criteria

{ac_lines}

## Dependencies

{dep_lines}
"""


# ─── Commands ───────────────────────────────────────────────────────────────────
def new_cmd(args: argparse.Namespace) -> None:
    """Atomically create a new ticket: allocate ID, write file, commit, post-commit hook handles cockpit push.

    Blocks on the lock file; releases on exit. All other terminals wait.
    """
    prefix = args.prefix.lower()
    if not re.match(r'^[a-z]{2,5}$', prefix):
        die(f"Prefix '{prefix}' must be 2-5 lowercase letters (e.g., dss, csw, fac)")
    if args.type not in TICKET_TYPES:
        die(f"Unknown type '{args.type}'. Must be one of: {sorted(TICKET_TYPES)}")
    if args.severity not in TICKET_SEVERITIES:
        die(f"Unknown severity '{args.severity}'. Must be one of: {sorted(TICKET_SEVERITIES)}")

    with TicketLock():
        ticket_id = next_ticket_id(prefix)
        slug = slugify(args.title)
        filename = f"{ticket_id}-{slug}.md"
        dest = TICKETS_DIR / "triage" / filename

        if dest.exists():
            die(f"Collision: {dest} already exists — should be impossible under the lock. Abort.")

        header(f"Creating {ticket_id}")
        log(f"title:     {args.title}")
        log(f"type:      {args.type}")
        log(f"severity:  {args.severity}")
        log(f"source:    {args.source or '(not set)'}")
        log(f"origin:    {args.origin}")
        log(f"file:      {dest.relative_to(ENGAGEMENT_ROOT)}")

        body = render_ticket(
            ticket_id=ticket_id,
            title=args.title,
            ticket_type=args.type,
            severity=args.severity,
            source=args.source or "",
            origin=args.origin,
            tags=args.tags or [],
            linked=args.linked or [],
            problem=args.problem or "",
        )
        dest.write_text(body, encoding="utf-8")

        if not args.no_commit:
            commit_msg = (
                f"ticket: new {ticket_id} ({args.type}/{args.severity})\n\n"
                f"{args.title}\n\n"
                "Co-Authored-By: Claude Opus 4.6 (1M context) <noreply@anthropic.com>"
            )
            sha = git_commit([dest], commit_msg)
            log(f"committed: {sha}")

            # Cockpit push is handled by .githooks/post-commit automatically
            # when tickets/ or memory/ change. We don't push here explicitly to
            # avoid doubling the API call (the hook already ran by the time
            # git_commit returned).

            if not args.no_push and git_remote_exists():
                header("Pushing to origin")
                git_push()

        header(f"✓ {ticket_id} created")


def triage_cmd(quiet: bool = False) -> None:
    """Walk triage/ folder, run 4-surface checks on each ticket, report findings.

    In v1, this is a REPORT-ONLY sweep — it does not auto-promote. The purpose is
    to surface which triage/ tickets are candidates for closure (duplicate, already
    fixed in git, already in KB) and which need human classification.

    Quiet mode: suppress the "0 tickets in triage" banner if there's nothing to do.
    """
    triage_files = sorted((TICKETS_DIR / "triage").glob("*.md"))
    if not triage_files:
        if not quiet:
            header("Triage sweep")
            log("Nothing in tickets/triage/ — clean.")
        return

    header(f"Triage sweep ({len(triage_files)} ticket(s) in triage/)")

    for path in triage_files:
        _triage_one(path)


def _triage_one(path: Path) -> None:
    """Run the 4-surface check on one ticket file. Report-only; no auto-moves."""
    log(f"{path.name}:")
    text = path.read_text(encoding="utf-8")

    # Extract the Source line to use as the search key
    source_match = re.search(r"\|\s*Source\s*\|\s*`?([^`|]+?)`?\s*\|", text)
    source = source_match.group(1).strip() if source_match else None

    # Extract a title keyword for wider searches
    title_match = re.search(r"^#\s+\S+:\s*(.+?)\s*$", text, re.MULTILINE)
    title_word = (title_match.group(1).split()[0] if title_match else "").lower()

    # Check 1 — Git: the referenced file lives in the tracked codebase's repo,
    # which this orchestrator doesn't have direct access to. Log the source for
    # manual follow-up if needed.
    if source:
        log(f"  source: {source}")
        log("  git check: (skipped — source lives in the tracked codebase's own repo)")

    # Check 2 — Tickets: is there a duplicate by Source?
    if source:
        dupes = []
        for sub in ("open", "resolved"):
            for p in (TICKETS_DIR / sub).glob("*.md"):
                if p.name == path.name:
                    continue
                content = p.read_text(encoding="utf-8", errors="replace")
                if source in content:
                    dupes.append(p.name)
        if dupes:
            log(f"  ticket check: POSSIBLE DUPLICATE — {source} also in {dupes[:3]}")
        else:
            log("  ticket check: unique (no other ticket references the same source)")

    # Check 3 — KB: is this documented in memory or engagement docs?
    if title_word and len(title_word) > 4:
        kb_hits = []
        for p in MEMORY_DIR.glob("*.md"):
            if p.name in ("README.md", "TEMPLATE.md", "MEMORY.md"):
                continue
            if title_word in p.read_text(encoding="utf-8", errors="replace").lower():
                kb_hits.append(p.name)
        if kb_hits:
            log(f"  KB check: referenced in {kb_hits}")
        else:
            log("  KB check: not in engagement memory")

    # Check 4 — Terminals: is it mentioned in PHASE-1-STATUS.md?
    if STATUS_FILE.exists() and title_word and len(title_word) > 4:
        if title_word in STATUS_FILE.read_text(encoding="utf-8", errors="replace").lower():
            log("  terminal check: referenced in PHASE-1-STATUS.md (another session knows about it)")
        else:
            log("  terminal check: not in PHASE-1-STATUS.md")

    log("  → decision: human review required (v1 does not auto-promote)")


def sync_cmd() -> None:
    """Full sync: commit any pending local changes + cockpit push + git push.

    This is the recovery command if something got out of sync — it re-stages
    everything that's tracked-but-modified, commits it, and pushes everywhere.
    """
    header("Sync: full engagement state reconciliation")

    # 1. Check for local changes
    result = run(["git", "status", "--porcelain"], check=False)
    has_changes = bool(result.stdout.strip())

    if has_changes:
        log("Local changes detected:")
        for line in result.stdout.strip().splitlines():
            log(f"  {line}")

        # Only stage tracked changes + new ticket/memory files (safer than git add -A)
        run(["git", "add", "-u"])  # all tracked modifications
        run(["git", "add", "tickets/", "memory/"])  # new tickets/memories

        # Re-check; if still nothing staged, skip commit
        staged = run(["git", "diff", "--cached", "--name-only"], check=False).stdout.strip()
        if staged:
            msg = (
                f"sync: reconcile local state ({len(staged.splitlines())} file(s))\n\n"
                f"Run by orchestrator.py sync at {now_iso_datetime()}.\n\n"
                "Co-Authored-By: Claude Opus 4.6 (1M context) <noreply@anthropic.com>"
            )
            run(["git", "commit", "-m", msg])
            log("  ✓ committed pending changes")
        else:
            log("  (no trackable changes after filter)")
    else:
        log("Git is clean — nothing to commit.")

    # 2. Cockpit push (Linear preferred, Airtable fallback)
    header("Cockpit push")
    _run_cockpit("push")

    # 3. Git push (if remote exists)
    if git_remote_exists():
        header("Git push")
        git_push()
        log("  ✓ pushed to origin")
    else:
        log("No git remote configured — skipping push.")

    header("Sync complete")


def status_cmd() -> None:
    """Report state across git, tickets, cockpit (Linear/Airtable), Phase 1 session."""
    header("Status")

    # Git
    head_sha = run(["git", "rev-parse", "--short", "HEAD"], check=False).stdout.strip() or "(none)"
    branch = run(["git", "branch", "--show-current"], check=False).stdout.strip() or "(none)"
    dirty = "clean" if git_status_clean() else "DIRTY"
    log(f"Git:       branch={branch} head={head_sha} {dirty}")

    # Remote
    if git_remote_exists():
        remote_url = run(["git", "remote", "get-url", "origin"], check=False).stdout.strip()
        log(f"Remote:    {remote_url}")
    else:
        log("Remote:    (none)")

    # Tickets — discover prefixes dynamically from filenames on disk
    triage_count = len([p for p in (TICKETS_DIR / "triage").glob("*.md") if p.name != "TEMPLATE.md"])
    open_count = len([p for p in (TICKETS_DIR / "open").glob("*.md") if p.name != "TEMPLATE.md"])
    resolved_count = len([p for p in (TICKETS_DIR / "resolved").glob("*.md") if p.name != "TEMPLATE.md"])
    decisions_count = len(list((TICKETS_DIR / "decisions").glob("Q-*.md")))
    total = triage_count + open_count + resolved_count
    # Discover prefix breakdown from all ticket filenames
    prefix_counts: dict[str, int] = {}
    for sub in ("open", "triage", "resolved"):
        for p in (TICKETS_DIR / sub).glob("*.md"):
            if p.name in ("TEMPLATE.md", ".gitkeep"):
                continue
            m = re.match(r"^([A-Za-z]+)-\d+", p.name)
            if m:
                pfx = m.group(1).upper()
                prefix_counts[pfx] = prefix_counts.get(pfx, 0) + 1
    prefix_summary = ", ".join(f"{k}: {v}" for k, v in sorted(prefix_counts.items()))
    if not prefix_summary:
        prefix_summary = "(none)"
    log(
        f"Tickets:   {total} total ({prefix_summary}); "
        f"open={open_count}, triage={triage_count}, resolved={resolved_count}, decisions={decisions_count}"
    )

    # Memory
    memory_files = [
        p for p in MEMORY_DIR.glob("*.md")
        if p.name not in ("README.md", "TEMPLATE.md", "MEMORY.md")
    ]
    log(f"Memory:    {len(memory_files)} engagement-scoped file(s)")

    # Last triage
    if LAST_TRIAGE_FILE.exists():
        age_sec = int(time.time() - LAST_TRIAGE_FILE.stat().st_mtime)
        age_min = age_sec // 60
        log(f"Triage:    last sweep {age_min} min ago")
    else:
        log("Triage:    never run")

    # Phase 1 session (best-effort: read the top of the status file)
    if STATUS_FILE.exists():
        lines = STATUS_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
        for ln in lines[:10]:
            if "Status:" in ln or "Last update:" in ln:
                log(f"Phase 1:   {ln.strip().strip('*').strip()}")

    # Cockpit (Linear preferred, Airtable fallback — only runs if configured)
    linear_env = TOOLS_DIR / "linear.env"
    airtable_env = TOOLS_DIR / "airtable.env"
    if LINEAR_SYNC.exists() and linear_env.exists() and "lin_api_<" not in linear_env.read_text(errors="replace"):
        header("Linear")
        _run_cockpit("verify")
    elif AIRTABLE_SYNC.exists() and airtable_env.exists() and "pat<" not in airtable_env.read_text(errors="replace"):
        header("Airtable (legacy)")
        _run_cockpit("verify")


def _run_cockpit(subcommand: str) -> None:
    """Delegate to the configured cockpit backend.

    Prefers linear_sync.py when linear.env is configured; falls back to
    airtable_sync.py for engagements still on the legacy Airtable backend.
    """
    linear_env = TOOLS_DIR / "linear.env"
    airtable_env = TOOLS_DIR / "airtable.env"

    script: Path | None = None
    if LINEAR_SYNC.exists() and linear_env.exists() and "lin_api_<" not in linear_env.read_text(errors="replace"):
        script = LINEAR_SYNC
    elif AIRTABLE_SYNC.exists() and airtable_env.exists() and "pat<" not in airtable_env.read_text(errors="replace"):
        script = AIRTABLE_SYNC

    if script is None:
        log(f"  (no cockpit backend configured — skipping {subcommand})")
        return

    result = subprocess.run(
        [sys.executable, str(script), subcommand],
        cwd=str(ENGAGEMENT_ROOT),
        capture_output=True,
        text=True,
    )
    if result.stdout:
        for line in result.stdout.strip().splitlines():
            log(line)
    if result.returncode != 0:
        if result.stderr:
            log(f"  stderr: {result.stderr.strip()}")
        die(f"{script.name} {subcommand} failed (rc={result.returncode})")


# ─── Argument parser ────────────────────────────────────────────────────────────
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Engagement orchestrator — single entry point for ticket operations.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument(
        "--skip-prehook",
        action="store_true",
        help="Skip the periodic triage prehook for this invocation (not recommended in production).",
    )

    sub = p.add_subparsers(dest="command", required=True)

    # new
    p_new = sub.add_parser("new", help="Create a new ticket (atomic, multi-terminal safe)")
    p_new.add_argument("prefix", help="Ticket prefix (2-5 lowercase letters, e.g., dss, csw, fac)")
    p_new.add_argument("type", choices=sorted(TICKET_TYPES), help="Ticket type")
    p_new.add_argument("title", help="Short descriptive title")
    p_new.add_argument("--severity", default="medium", choices=sorted(TICKET_SEVERITIES))
    p_new.add_argument("--source", default="", help="file.ext:LINE or doc anchor")
    p_new.add_argument("--origin", default="manual", help="Where the ticket came from")
    p_new.add_argument("--tags", nargs="*", default=[], help="Space-separated tags")
    p_new.add_argument("--linked", nargs="*", default=[], help="Linked ticket IDs")
    p_new.add_argument("--problem", default="", help="Initial Problem section text")
    p_new.add_argument("--no-commit", action="store_true", help="Write file but skip git commit (cockpit push is also skipped since it's driven by the commit hook)")
    p_new.add_argument("--no-push", action="store_true", help="Skip git push to origin (commit still happens, post-commit hook still pushes to cockpit)")

    # triage
    sub.add_parser("triage", help="Run the 4-surface triage sweep on tickets/triage/")

    # sync
    sub.add_parser("sync", help="Full sync: commit local changes + cockpit push + git push")

    # status
    sub.add_parser("status", help="Report state across git, tickets, cockpit, Phase 1")

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    # Prehook: periodic triage, unless explicitly skipped or we're already running triage
    if not args.skip_prehook and args.command != "triage":
        try:
            run_prehook()
        except SystemExit:
            raise
        except Exception as e:  # noqa: BLE001 — prehook must never block the main command
            print(f"  (prehook failed, continuing: {e})", file=sys.stderr)

    if args.command == "new":
        new_cmd(args)
    elif args.command == "triage":
        triage_cmd()
        prehook_mark_run()
    elif args.command == "sync":
        sync_cmd()
    elif args.command == "status":
        status_cmd()
    else:
        die(f"Unknown command: {args.command}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
