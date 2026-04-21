"""KB Health Dashboard — visual report of knowledge base state."""

import json
import os
from datetime import date


G = "\033[32m"  # green
R = "\033[31m"  # red
Y = "\033[33m"  # yellow
C = "\033[36m"  # cyan
X = "\033[0m"   # reset


def health_report(kb_dir: str):
    """Print a visual health dashboard for the knowledge base."""
    print()
    print("╔══════════════════════════════════════════════════════╗")
    print("║          repo-brain Health Report                    ║")
    print(f"║ Generated: {date.today()}                              ║")
    print("╚══════════════════════════════════════════════════════╝")
    print()

    total_files = 0
    total_bytes = 0

    # ─── Registry ───
    print("┌─── Registry Coverage ───────────────────────────────┐")
    reg_dir = os.path.join(kb_dir, "registry")
    if os.path.exists(reg_dir):
        for f in sorted(os.listdir(reg_dir)):
            if not f.endswith(".json"):
                continue
            total_files += 1
            fpath = os.path.join(reg_dir, f)
            total_bytes += os.path.getsize(fpath)
            try:
                with open(fpath) as fh:
                    data = json.load(fh)
                meta = data.get("_meta", {})
                gen = meta.get("generated", "?")
                totals = {k: v for k, v in meta.items() if k.startswith("total_")}
                count_str = ", ".join(f"{v} {k.replace('total_', '')}" for k, v in totals.items())
                if not count_str:
                    count_str = "?"
                print(f"│  {G}{f:20s}{X} {count_str:>30s}  ({gen})")
            except (json.JSONDecodeError, IOError):
                print(f"│  {R}{f:20s} ERROR{X}")
    else:
        print(f"│  {R}registry/ directory missing{X}")
    print("└────────────────────────────────────────────────────┘")
    print()

    # ─── Graphs ───
    print("┌─── Graph Coverage ──────────────────────────────────┐")
    graphs_dir = os.path.join(kb_dir, "graphs")
    if os.path.exists(graphs_dir):
        for f in sorted(os.listdir(graphs_dir)):
            if not f.endswith(".json"):
                continue
            total_files += 1
            fpath = os.path.join(graphs_dir, f)
            total_bytes += os.path.getsize(fpath)
            if os.path.getsize(fpath) > 0:
                print(f"│  {G}{f:40s}  EXISTS{X}")
            else:
                print(f"│  {R}{f:40s}  EMPTY{X}")
    else:
        print(f"│  {Y}graphs/ directory missing{X}")
    print("└────────────────────────────────────────────────────┘")
    print()

    # ─── Traces ───
    print("┌─── Traces ──────────────────────────────────────────┐")
    traces_dir = os.path.join(kb_dir, "traces")
    if os.path.exists(traces_dir):
        for f in sorted(os.listdir(traces_dir)):
            if f.endswith(".md") and f not in ("TEMPLATE.md", "TRACE-TEMPLATE.md"):
                total_files += 1
                fpath = os.path.join(traces_dir, f)
                total_bytes += os.path.getsize(fpath)
                lines = sum(1 for _ in open(fpath))
                print(f"│  {f:40s}  {Y}{lines:4d} lines{X}")
        if not any(f.endswith(".md") and f not in ("TEMPLATE.md", "TRACE-TEMPLATE.md")
                   for f in os.listdir(traces_dir)):
            print(f"│  {Y}No traces yet (see TRACE-TEMPLATE.md){X}")
    else:
        print(f"│  {Y}traces/ directory missing{X}")
    print("└────────────────────────────────────────────────────┘")
    print()

    # ─── Patterns ───
    print("┌─── Patterns ────────────────────────────────────────┐")
    patterns_dir = os.path.join(kb_dir, "patterns")
    if os.path.exists(patterns_dir):
        for f in sorted(os.listdir(patterns_dir)):
            if f.endswith(".md"):
                total_files += 1
                fpath = os.path.join(patterns_dir, f)
                total_bytes += os.path.getsize(fpath)
                lines = sum(1 for _ in open(fpath))
                print(f"│  {f:40s}  {Y}{lines:4d} lines{X}")
        if not any(f.endswith(".md") for f in os.listdir(patterns_dir)):
            print(f"│  {Y}No patterns yet{X}")
    else:
        print(f"│  {Y}patterns/ directory missing{X}")
    print("└────────────────────────────────────────────────────┘")
    print()

    # ─── Annotations ───
    print("┌─── Annotations ─────────────────────────────────────┐")
    ann_dir = os.path.join(kb_dir, "annotations")
    if os.path.exists(ann_dir):
        for f in sorted(os.listdir(ann_dir)):
            if f.endswith(".md"):
                total_files += 1
                fpath = os.path.join(ann_dir, f)
                total_bytes += os.path.getsize(fpath)
                lines = sum(1 for _ in open(fpath))
                print(f"│  {f:40s}  {Y}{lines:4d} lines{X}")
    else:
        print(f"│  {Y}annotations/ directory missing{X}")
    print("└────────────────────────────────────────────────────┘")
    print()

    # ─── Summary ───
    size_str = f"{total_bytes / 1024:.1f} KB" if total_bytes < 1024 * 1024 else f"{total_bytes / 1024 / 1024:.1f} MB"
    print(f"Total: {total_files} files, {size_str}")


if __name__ == "__main__":
    import sys
    kb_path = sys.argv[1] if len(sys.argv) > 1 else "ai_knowledge_base"
    health_report(kb_path)
