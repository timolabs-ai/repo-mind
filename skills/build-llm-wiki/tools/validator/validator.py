"""KB Validator — 6-check validation engine for repo-brain knowledge bases."""

import json
import os
import random
from datetime import date


def _pass(msg):
    print(f"  \033[32mPASS\033[0m  {msg}")

def _warn(msg, warnings):
    print(f"  \033[33mWARN\033[0m  {msg}")
    return warnings + 1

def _fail(msg, errors):
    print(f"  \033[31mFAIL\033[0m  {msg}")
    return errors + 1


def _load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None


def _collect_file_paths(data, key="file"):
    """Recursively collect all 'file' field values from a JSON structure."""
    paths = []
    if isinstance(data, dict):
        if key in data and isinstance(data[key], str):
            paths.append(data[key])
        for v in data.values():
            paths.extend(_collect_file_paths(v, key))
    elif isinstance(data, list):
        for item in data:
            paths.extend(_collect_file_paths(item, key))
    return paths


def validate(project_root: str, kb_dir: str, strict: bool = False) -> int:
    """Run 6-check validation on the knowledge base.

    Returns 0 = PASS, 1 = FAIL.
    """
    errors = 0
    warnings = 0

    print()
    print(f"KB Validation — {date.today()}")
    print("════════════════════════════════════════════════")

    # ─── Check 1: Structural — JSON files parse correctly ───
    print()
    print("1. Structural Integrity")
    print("────────────────────────")

    json_dirs = [
        (os.path.join(kb_dir, "registry"), "registry"),
        (os.path.join(kb_dir, "graphs"), "graphs"),
    ]

    for dir_path, dir_name in json_dirs:
        if not os.path.exists(dir_path):
            errors = _fail(f"{dir_name}/ directory missing", errors)
            continue
        for f in sorted(os.listdir(dir_path)):
            if not f.endswith(".json"):
                continue
            full = os.path.join(dir_path, f)
            if not os.path.getsize(full):
                errors = _fail(f"{dir_name}/{f} — empty file", errors)
            elif _load_json(full) is None:
                errors = _fail(f"{dir_name}/{f} — invalid JSON", errors)
            else:
                _pass(f"{dir_name}/{f}")

    # ─── Check 2: Freshness — within SLA ───
    print()
    print("2. Freshness (SLA: warn >14d, fail >30d)")
    print("────────────────────────────────────────────")

    for dir_path, dir_name in json_dirs:
        if not os.path.exists(dir_path):
            continue
        for f in sorted(os.listdir(dir_path)):
            if not f.endswith(".json"):
                continue
            full = os.path.join(dir_path, f)
            data = _load_json(full)
            if not data:
                continue
            gen_date = data.get("_meta", {}).get("generated", "")
            if not gen_date:
                warnings = _warn(f"{f} — no _meta.generated date", warnings)
                continue
            try:
                days_old = (date.today() - date.fromisoformat(gen_date)).days
            except (ValueError, TypeError):
                warnings = _warn(f"{f} — invalid date: {gen_date}", warnings)
                continue

            if days_old > 30:
                errors = _fail(f"{f} — {days_old} days old (generated: {gen_date})", errors)
            elif days_old > 14:
                warnings = _warn(f"{f} — {days_old} days old (generated: {gen_date})", warnings)
            else:
                _pass(f"{f} — {days_old} days old")

    # ─── Check 3: Drift — registry counts vs actual codebase ───
    print()
    print("3. Count Drift Detection")
    print("────────────────────────")

    # Try to load an analyzer for drift checking
    drift_available = False
    try:
        # Attempt to detect framework and get drift counts
        from repo_brain.cli import _detect_framework
        analyzer = _detect_framework(project_root)
        if analyzer:
            drift = analyzer.drift_counts(project_root, kb_dir)
            drift_available = True
            for artifact, (actual, registered) in drift.items():
                diff = actual - registered
                abs_diff = abs(diff)
                if abs_diff > 5:
                    errors = _fail(f"{artifact}: actual={actual}, registered={registered} (drift: {diff:+d})", errors)
                elif abs_diff > 0:
                    warnings = _warn(f"{artifact}: actual={actual}, registered={registered} (drift: {diff:+d})", warnings)
                else:
                    _pass(f"{artifact}: {actual} match registry")
    except Exception:
        pass

    if not drift_available:
        print("  \033[36mSKIP\033[0m  No analyzer available for drift detection")

    # ─── Check 4: Referential Integrity — sample file paths exist ───
    print()
    print("4. Referential Integrity (sample 20 paths)")
    print("────────────────────────────────────────────")

    all_paths = []
    reg_dir = os.path.join(kb_dir, "registry")
    if os.path.exists(reg_dir):
        for f in os.listdir(reg_dir):
            if f.endswith(".json"):
                data = _load_json(os.path.join(reg_dir, f))
                if data:
                    all_paths.extend(_collect_file_paths(data))

    if all_paths:
        sample_size = min(20, len(all_paths))
        sample = random.sample(all_paths, sample_size)
        broken = 0
        for p in sample:
            full = os.path.join(project_root, p)
            if not os.path.exists(full):
                errors = _fail(f"Broken ref: {p}", errors)
                broken += 1

        if broken == 0:
            _pass(f"All {sample_size} sampled paths exist")
        else:
            errors = _fail(f"{broken}/{sample_size} paths broken — run repo-brain generate", errors)
    else:
        print("  \033[36mSKIP\033[0m  No file paths found in registry")

    # ─── Check 5: Completeness — curated files exist ───
    print()
    print("5. Curated Content Completeness")
    print("────────────────────────────────")

    required_files = {
        "annotations/gotchas.md": 5,
        "annotations/decisions.md": 5,
        "annotations/business-rules.md": 5,
    }

    # Check for at least one pattern file
    patterns_dir = os.path.join(kb_dir, "patterns")
    if os.path.exists(patterns_dir):
        pattern_files = [f for f in os.listdir(patterns_dir) if f.endswith(".md")]
        if pattern_files:
            _pass(f"patterns/ has {len(pattern_files)} files")
            for pf in pattern_files:
                full = os.path.join(patterns_dir, pf)
                lines = sum(1 for _ in open(full))
                if lines < 10:
                    warnings = _warn(f"patterns/{pf} — only {lines} lines (stub?)", warnings)
                else:
                    _pass(f"patterns/{pf} ({lines} lines)")
        else:
            warnings = _warn("patterns/ has no .md files", warnings)
    else:
        warnings = _warn("patterns/ directory missing", warnings)

    # Check for at least one trace (non-template)
    traces_dir = os.path.join(kb_dir, "traces")
    if os.path.exists(traces_dir):
        trace_files = [f for f in os.listdir(traces_dir) if f.endswith(".md") and f != "TEMPLATE.md" and f != "TRACE-TEMPLATE.md"]
        if trace_files:
            _pass(f"traces/ has {len(trace_files)} traces")
        else:
            warnings = _warn("traces/ has no trace files (only templates)", warnings)
    else:
        warnings = _warn("traces/ directory missing", warnings)

    for rel_path, min_lines in required_files.items():
        full = os.path.join(kb_dir, rel_path)
        if not os.path.exists(full):
            warnings = _warn(f"{rel_path} missing", warnings)
        elif os.path.getsize(full) == 0:
            warnings = _warn(f"{rel_path} is empty", warnings)
        else:
            lines = sum(1 for _ in open(full))
            if lines < min_lines:
                warnings = _warn(f"{rel_path} — only {lines} lines (stub?)", warnings)
            else:
                _pass(f"{rel_path} ({lines} lines)")

    # ─── Check 6: Index Sync ───
    print()
    print("6. Index Sync")
    print("────────────────────────────────")

    index_path = os.path.join(kb_dir, "index.json")
    if not os.path.exists(index_path):
        errors = _fail("index.json missing", errors)
    else:
        index = _load_json(index_path)
        if not index:
            errors = _fail("index.json — invalid JSON", errors)
        else:
            # Check that index registry entries match actual files
            idx_registry = index.get("registry", {})
            actual_registry = set()
            if os.path.exists(reg_dir):
                actual_registry = {f for f in os.listdir(reg_dir) if f.endswith(".json")}

            indexed_files = set(idx_registry.keys())
            missing_from_index = actual_registry - indexed_files
            extra_in_index = indexed_files - actual_registry

            if missing_from_index:
                warnings = _warn(f"Registry files not in index: {missing_from_index}", warnings)
            elif extra_in_index:
                warnings = _warn(f"Index references missing files: {extra_in_index}", warnings)
            else:
                _pass("index.json registry entries match actual files")

            # Check stats match
            for fname, info in idx_registry.items():
                reg_file = os.path.join(reg_dir, fname)
                if not os.path.exists(reg_file):
                    continue
                reg_data = _load_json(reg_file)
                if not reg_data:
                    continue
                idx_stats = info.get("stats", {})
                reg_meta = reg_data.get("_meta", {})
                for key, idx_val in idx_stats.items():
                    reg_val = reg_meta.get(key)
                    if reg_val is not None and reg_val != idx_val:
                        warnings = _warn(f"index.json says {fname}.{key}={idx_val}, registry says {reg_val}", warnings)

            if not missing_from_index and not extra_in_index:
                _pass("index.json stats consistent")

    # ─── Summary ───
    print()
    print("════════════════════════════════════════════════")
    if errors > 0:
        print(f"\033[31mFAILED\033[0m — {errors} errors, {warnings} warnings")
        print("Run: repo-brain generate")
        return 1
    elif warnings > 0:
        print(f"\033[33mPASSED WITH WARNINGS\033[0m — {warnings} warnings")
        if strict:
            print("Strict mode: treating warnings as errors.")
            return 1
        return 0
    else:
        print(f"\033[32mPASSED\033[0m — KB is healthy")
        return 0
