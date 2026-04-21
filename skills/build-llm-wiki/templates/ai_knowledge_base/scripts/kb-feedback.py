#!/usr/bin/env python3
"""kb-feedback.py — Append-only feedback log + aggregation for the ai_knowledge_base/.

Writes to `ai_knowledge_base/feedback.jsonl` — one JSON object per line, never rewritten.

Feedback kinds:
    drift         — the KB's registry/graph disagrees with reality
    missing       — a question was asked but the KB couldn't answer
    wrong         — a KB answer was factually incorrect
    useful        — positive signal that a specific KB file was decisive
    suggestion    — someone wants the KB to track a new thing

Commands:
    add <kind> [--target <path>] [--message "..."]    append a new feedback entry
    summary                                            print a per-kind count summary
    recent [N]                                         show the last N entries (default 20)
    target-hotlist                                     file paths that appear in feedback most often
"""

from __future__ import annotations
import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
KB_DIR = SCRIPT_DIR.parent
FEEDBACK_FILE = KB_DIR / "feedback.jsonl"

KINDS = ["drift", "missing", "wrong", "useful", "suggestion"]


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def read_entries() -> list[dict]:
    if not FEEDBACK_FILE.exists():
        return []
    out: list[dict] = []
    for line in FEEDBACK_FILE.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "_meta" in d:
            continue  # header line
        out.append(d)
    return out


def cmd_add(args: argparse.Namespace) -> int:
    if args.kind not in KINDS:
        print(f"Invalid kind '{args.kind}'. Must be one of: {KINDS}", file=sys.stderr)
        return 2
    entry = {
        "ts": now_iso(),
        "kind": args.kind,
        "target": args.target or "",
        "message": args.message or "",
    }
    # Append-only; never rewrite an existing line.
    with FEEDBACK_FILE.open("a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"✓ appended {args.kind} entry")
    return 0


def cmd_summary(_: argparse.Namespace) -> int:
    entries = read_entries()
    if not entries:
        print("(no feedback yet)")
        return 0
    by_kind = Counter(e.get("kind", "?") for e in entries)
    print(f"Total entries: {len(entries)}")
    for kind, n in by_kind.most_common():
        print(f"  {kind:12s} {n}")
    return 0


def cmd_recent(args: argparse.Namespace) -> int:
    entries = read_entries()
    n = args.n
    for e in entries[-n:]:
        ts = e.get("ts", "?")
        kind = e.get("kind", "?")
        tgt = e.get("target", "")
        msg = e.get("message", "")[:120]
        print(f"[{ts}] {kind:10s} {tgt:40s} {msg}")
    return 0


def cmd_target_hotlist(_: argparse.Namespace) -> int:
    entries = read_entries()
    counter = Counter(e.get("target", "") for e in entries if e.get("target"))
    if not counter:
        print("(no targets in feedback)")
        return 0
    print("File paths / targets appearing most in feedback:")
    for target, n in counter.most_common(20):
        print(f"  {n:3d}  {target}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add", help="append a feedback entry")
    a.add_argument("kind", choices=KINDS)
    a.add_argument("--target", help="file path / symbol / registry key the feedback is about")
    a.add_argument("--message", help="free-text note")
    a.set_defaults(func=cmd_add)

    s = sub.add_parser("summary", help="per-kind count summary")
    s.set_defaults(func=cmd_summary)

    r = sub.add_parser("recent", help="show the last N entries")
    r.add_argument("n", type=int, nargs="?", default=20)
    r.set_defaults(func=cmd_recent)

    t = sub.add_parser("target-hotlist", help="file paths most mentioned in feedback")
    t.set_defaults(func=cmd_target_hotlist)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
