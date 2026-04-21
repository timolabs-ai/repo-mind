"""KB Feedback Tracker — logs usage events and analyzes effectiveness."""

import json
import os
import shutil
from collections import Counter, defaultdict
from datetime import date, datetime


def _feedback_file(kb_dir):
    return os.path.join(kb_dir, "feedback.jsonl")


def log_event(kb_dir, tool, query, found, useful=None, note="", auto_logged=False):
    """Append a feedback event to the log."""
    event = {
        "timestamp": datetime.now().isoformat(),
        "tool": tool,
        "query": query,
        "found": found,
        "useful": useful,
        "note": note,
        "auto_logged": auto_logged
    }
    with open(_feedback_file(kb_dir), "a") as f:
        f.write(json.dumps(event) + "\n")
    return event


def load_events(kb_dir):
    """Load all feedback events."""
    events = []
    path = _feedback_file(kb_dir)
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        events.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
    return events


def report(kb_dir):
    """Print effectiveness report."""
    events = load_events(kb_dir)
    if not events:
        print("No feedback events recorded yet.")
        print("Use repo-brain with MCP tools to start tracking.")
        return

    total = len(events)
    found_count = sum(1 for e in events if e.get("found"))
    explicit = [e for e in events if e.get("useful") is not None]
    useful_count = sum(1 for e in events if e.get("useful") is True)
    miss_count = sum(1 for e in events if e.get("found") is False)
    stale_count = sum(1 for e in events if e.get("found") and e.get("useful") is False)

    hit_rate = (found_count / total * 100) if total else 0
    useful_rate = (useful_count / len(explicit) * 100) if explicit else 0
    effectiveness = (useful_count / total * 100) if total else 0

    print("═══════════════════════════════════════════════")
    print("  KB Effectiveness Report")
    print(f"  Period: {events[0]['timestamp'][:10]} to {events[-1]['timestamp'][:10]}")
    print(f"  Total events: {total}")
    print("═══════════════════════════════════════════════")
    print()

    print("Key Metrics")
    print("───────────")
    print(f"  Hit rate:          {hit_rate:.0f}% ({found_count}/{total} queries found something)")
    print(f"  Usefulness rate:   {useful_rate:.0f}% ({useful_count}/{len(explicit)} hits were useful)")
    print(f"  Effectiveness:     {effectiveness:.0f}% ({useful_count}/{total} led to useful outcome)")
    print(f"  Miss rate:         {miss_count} queries found nothing")
    print(f"  Staleness issues:  {stale_count} times KB had wrong/outdated info")
    print()

    print("By Tool")
    print("───────")
    tool_stats = defaultdict(lambda: {"total": 0, "found": 0, "useful": 0})
    for e in events:
        t = e.get("tool", "unknown")
        tool_stats[t]["total"] += 1
        if e.get("found"):
            tool_stats[t]["found"] += 1
        if e.get("useful"):
            tool_stats[t]["useful"] += 1

    for tool, stats in sorted(tool_stats.items(), key=lambda x: -x[1]["total"]):
        eff = (stats["useful"] / stats["total"] * 100) if stats["total"] else 0
        print(f"  {tool:25s}  {stats['total']:3d} queries  {eff:.0f}% effective")

    print()
    print("Weekly Trend")
    print("────────────")
    weekly = defaultdict(lambda: {"total": 0, "useful": 0})
    for e in events:
        d = date.fromisoformat(e["timestamp"][:10])
        week_key = f"{d.isocalendar()[0]}-W{d.isocalendar()[1]:02d}"
        weekly[week_key]["total"] += 1
        if e.get("useful"):
            weekly[week_key]["useful"] += 1

    for week, stats in sorted(weekly.items()):
        eff = (stats["useful"] / stats["total"] * 100) if stats["total"] else 0
        bar = "█" * int(eff / 5)
        print(f"  {week}  {stats['total']:3d} queries  {eff:3.0f}% {bar}")

    print()
    print("Recommendations")
    print("────────────────")
    if miss_count > total * 0.3:
        print("  - HIGH miss rate. Run: repo-brain feedback gaps")
    if stale_count > total * 0.1:
        print("  - STALENESS detected. Run: repo-brain generate")
    if useful_rate < 70 and len(explicit) > 5:
        print("  - LOW usefulness. Consider enriching registry data.")
    if effectiveness > 80:
        print("  - KB is performing well.")
    if not explicit:
        print("  - No explicit feedback yet. Use kb_feedback MCP tool to rate results.")


def gaps(kb_dir):
    """Show KB gaps — queries that returned no results."""
    events = load_events(kb_dir)
    misses = [e for e in events if e.get("found") is False]

    if not misses:
        print("No misses recorded.")
        return

    print("═══════════════════════════════════════════════")
    print(f"  KB Gaps — {len(misses)} queries found nothing")
    print("═══════════════════════════════════════════════")
    print()

    by_tool = defaultdict(list)
    for m in misses:
        by_tool[m.get("tool", "unknown")].append(m)

    for tool, items in sorted(by_tool.items()):
        print(f"{tool}:")
        query_counts = Counter(item["query"] for item in items)
        for query, count in query_counts.most_common(10):
            notes = [item["note"] for item in items if item["query"] == query and item.get("note")]
            note_str = f" — {notes[0]}" if notes else ""
            freq = f" (x{count})" if count > 1 else ""
            print(f'  - "{query}"{freq}{note_str}')
        print()

    all_queries = Counter(m["query"] for m in misses)
    print("Actionable Items")
    print("─────────────────")
    for query, count in all_queries.most_common(5):
        if count >= 2:
            print(f'  PRIORITY: "{query}" searched {count} times but never found')
        else:
            print(f'  Consider: Add coverage for "{query}"')


def stale(kb_dir):
    """Show staleness incidents — KB had wrong/outdated info."""
    events = load_events(kb_dir)
    stale_events = [e for e in events if e.get("found") and e.get("useful") is False]

    if not stale_events:
        print("No staleness incidents recorded.")
        return

    print("═══════════════════════════════════════════════")
    print(f"  Staleness Incidents — {len(stale_events)} times KB was wrong")
    print("═══════════════════════════════════════════════")
    print()

    for e in stale_events:
        print(f'  [{e["timestamp"][:10]}] {e["tool"]}("{e["query"]}")')
        if e.get("note"):
            print(f"    Note: {e['note']}")
        print()

    tool_counts = Counter(e["tool"] for e in stale_events)
    print("Affected Areas")
    print("───────────────")
    for tool, count in tool_counts.most_common():
        area = tool.replace("kb_find_", "").replace("kb_", "")
        print(f"  {area}: {count} incidents → run: repo-brain generate")


def reset(kb_dir):
    """Archive and reset feedback log."""
    path = _feedback_file(kb_dir)
    if os.path.exists(path):
        archive = f"{path}.{date.today().isoformat()}.bak"
        shutil.move(path, archive)
        print(f"Archived to {os.path.basename(archive)}")
    print("Feedback log reset.")


def run_feedback_command(kb_dir, args):
    """Dispatch CLI feedback subcommands."""
    cmd = getattr(args, "fb_command", None)
    if cmd == "report":
        report(kb_dir)
    elif cmd == "gaps":
        gaps(kb_dir)
    elif cmd == "stale":
        stale(kb_dir)
    elif cmd == "reset":
        reset(kb_dir)
    else:
        print("Usage: repo-brain feedback {report|gaps|stale|reset}")
    return 0
