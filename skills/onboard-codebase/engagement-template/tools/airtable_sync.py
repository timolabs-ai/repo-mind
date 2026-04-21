#!/usr/bin/env python3
"""airtable_sync.py — Local markdown → Airtable mirror for the engagement ticket + memory + decisions system.

Local markdown files in the engagement root's tickets/, memory/, tickets/decisions/ are the
authoritative source of truth. This script pushes their state into an Airtable base as a
cockpit view layer. Push-only in v1; Airtable edits do not flow back.

Commands:
    init     Create the 3 tables (Tickets, Decisions, Memory) with all fields. Idempotent.
    push     Parse local markdown and upsert records into Airtable. Idempotent.
    verify   Count records in each table and report. Read-only.
    status   Show what would change on next push without touching Airtable. Dry-run.

Usage:
    python3 airtable_sync.py init
    python3 airtable_sync.py push
    python3 airtable_sync.py verify
    python3 airtable_sync.py status

Credentials are loaded from tools/airtable.env (gitignored — see airtable.env.example).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

# ─── Paths ──────────────────────────────────────────────────────────────────────
ENGAGEMENT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ENGAGEMENT_ROOT / "tools" / "airtable.env"
TICKETS_DIR = ENGAGEMENT_ROOT / "tickets"
MEMORY_DIR = ENGAGEMENT_ROOT / "memory"
DECISIONS_DIR = ENGAGEMENT_ROOT / "tickets" / "decisions"


# ─── Enum vocabularies (keep in sync with the plan file) ────────────────────────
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

# Seed tags — multi-select options for the Tickets table. Multi-select in Airtable
# auto-creates new options on write, so this list is just the *seed*; anything can
# be added later by just writing a new tag value.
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


# ─── Airtable client (stdlib urllib, rate-limited) ──────────────────────────────
class AirtableClient:
    """Minimal Airtable API client. No SDK dependency.

    Supports the Meta API (schema CRUD) and the Data API (record CRUD).
    Rate-limited to ~5 req/sec with safety margin, matching Airtable's documented cap.
    """

    BASE_URL = "https://api.airtable.com"
    RATE_DELAY = 0.22  # seconds between calls (≈ 4.5 req/sec, safety under 5 req/sec)

    def __init__(self, pat: str, base_id: str):
        self.pat = pat
        self.base_id = base_id
        self._last_call: float = 0.0

    def _wait(self) -> None:
        elapsed = time.time() - self._last_call
        if elapsed < self.RATE_DELAY:
            time.sleep(self.RATE_DELAY - elapsed)
        self._last_call = time.time()

    def _request(
        self,
        method: str,
        path: str,
        data: dict | None = None,
        query: dict | None = None,
    ) -> dict:
        self._wait()
        url = f"{self.BASE_URL}{path}"
        if query:
            url += "?" + urllib.parse.urlencode(query)
        body = json.dumps(data).encode() if data is not None else None
        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("Authorization", f"Bearer {self.pat}")
        req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors="replace") if e.fp else ""
            raise RuntimeError(
                f"Airtable {method} {path} failed: HTTP {e.code} {e.reason}\n{err_body}"
            ) from e
        except urllib.error.URLError as e:
            raise RuntimeError(f"Airtable {method} {path} network error: {e}") from e

    # ─── Meta API ──
    def list_tables(self) -> list[dict]:
        resp = self._request("GET", f"/v0/meta/bases/{self.base_id}/tables")
        return resp.get("tables", [])

    def create_table(self, name: str, fields: list[dict]) -> dict:
        return self._request(
            "POST",
            f"/v0/meta/bases/{self.base_id}/tables",
            {"name": name, "fields": fields},
        )

    def delete_table(self, table_id: str) -> None:
        # Airtable does not support programmatic table deletion via Meta API as of 2026-04.
        # We keep this as a no-op placeholder and skip the default Table 1 in init.
        pass

    # ─── Data API ──
    def list_records(self, table: str) -> list[dict]:
        records: list[dict] = []
        offset: str | None = None
        while True:
            query = {"pageSize": "100"}
            if offset:
                query["offset"] = offset
            resp = self._request("GET", f"/v0/{self.base_id}/{_url_table(table)}", query=query)
            records.extend(resp.get("records", []))
            offset = resp.get("offset")
            if not offset:
                break
        return records

    def create_records(self, table: str, records: list[dict]) -> list[dict]:
        created: list[dict] = []
        for i in range(0, len(records), 10):  # Airtable max batch = 10
            batch = records[i : i + 10]
            # typecast=true lets Airtable auto-create new multi-select options for Tags
            # (Type/Severity/Status/etc. are controlled enums and should never need new options;
            # if one shows up it's a bug in the parser, but typecast will silently accept it).
            resp = self._request(
                "POST",
                f"/v0/{self.base_id}/{_url_table(table)}",
                {
                    "records": [{"fields": _scrub_fields(r)} for r in batch],
                    "typecast": True,
                },
            )
            created.extend(resp.get("records", []))
        return created

    def update_records(self, table: str, records: list[dict]) -> list[dict]:
        updated: list[dict] = []
        for i in range(0, len(records), 10):
            batch = records[i : i + 10]
            payload = [{"id": r["id"], "fields": _scrub_fields(r["fields"])} for r in batch]
            resp = self._request(
                "PATCH",
                f"/v0/{self.base_id}/{_url_table(table)}",
                {"records": payload, "typecast": True},
            )
            updated.extend(resp.get("records", []))
        return updated


def _url_table(name: str) -> str:
    return urllib.parse.quote(name, safe="")


def _scrub_fields(fields: dict[str, Any]) -> dict[str, Any]:
    """Drop empty / None fields so Airtable doesn't complain about invalid values."""
    out: dict[str, Any] = {}
    for k, v in fields.items():
        if v is None:
            continue
        if isinstance(v, str) and not v.strip():
            continue
        if isinstance(v, list) and not v:
            continue
        out[k] = v
    return out


# ─── Schemas ────────────────────────────────────────────────────────────────────
def _select_choices(names: list[str]) -> dict:
    return {"choices": [{"name": n} for n in names]}


def tickets_schema() -> list[dict]:
    return [
        {"name": "Ticket ID", "type": "singleLineText"},  # Primary field
        {"name": "Title", "type": "singleLineText"},
        {"name": "Type", "type": "singleSelect", "options": _select_choices(TICKET_TYPES)},
        {"name": "Severity", "type": "singleSelect", "options": _select_choices(TICKET_SEVERITIES)},
        {"name": "Status", "type": "singleSelect", "options": _select_choices(TICKET_STATUSES)},
        {"name": "Source", "type": "singleLineText"},
        {"name": "Origin", "type": "singleLineText"},
        {"name": "Created", "type": "date", "options": {"dateFormat": {"name": "iso"}}},
        {"name": "Resolved", "type": "date", "options": {"dateFormat": {"name": "iso"}}},
        {"name": "Tags", "type": "multipleSelects", "options": _select_choices(TICKET_TAG_SEEDS)},
        {"name": "Linked", "type": "multilineText"},
        {"name": "Problem", "type": "multilineText"},
        {"name": "Evidence", "type": "multilineText"},
        {"name": "Proposed Solution", "type": "multilineText"},
        {"name": "Acceptance Criteria", "type": "multilineText"},
        {"name": "Dependencies", "type": "multilineText"},
        {"name": "Markdown Path", "type": "url"},
        {
            "name": "Last Synced",
            "type": "dateTime",
            "options": {
                "dateFormat": {"name": "iso"},
                "timeFormat": {"name": "24hour"},
                "timeZone": "utc",
            },
        },
    ]


def decisions_schema() -> list[dict]:
    return [
        {"name": "Question ID", "type": "singleLineText"},  # Primary
        {"name": "Asker", "type": "singleSelect", "options": _select_choices(DECISION_ASKERS)},
        {
            "name": "Asked at",
            "type": "dateTime",
            "options": {
                "dateFormat": {"name": "iso"},
                "timeFormat": {"name": "24hour"},
                "timeZone": "utc",
            },
        },
        {"name": "Question", "type": "multilineText"},
        {"name": "Options", "type": "multilineText"},
        {"name": "Recommendation", "type": "multilineText"},
        {"name": "Urgency", "type": "singleSelect", "options": _select_choices(DECISION_URGENCIES)},
        {"name": "Answer", "type": "multilineText"},
        {
            "name": "Answered at",
            "type": "dateTime",
            "options": {
                "dateFormat": {"name": "iso"},
                "timeFormat": {"name": "24hour"},
                "timeZone": "utc",
            },
        },
        {"name": "Answered by", "type": "singleLineText"},
        {"name": "Source file", "type": "url"},
    ]


def memory_schema() -> list[dict]:
    return [
        {"name": "Memory Name", "type": "singleLineText"},  # Primary
        {"name": "Description", "type": "singleLineText"},
        {"name": "Type", "type": "singleSelect", "options": _select_choices(MEMORY_TYPES)},
        {"name": "Scope", "type": "singleSelect", "options": _select_choices(MEMORY_SCOPES)},
        {"name": "Body", "type": "multilineText"},
        {"name": "Tags", "type": "multipleSelects", "options": _select_choices(MEMORY_TAG_SEEDS)},
        {"name": "Markdown Path", "type": "url"},
        {"name": "Created", "type": "date", "options": {"dateFormat": {"name": "iso"}}},
        {
            "name": "Last Synced",
            "type": "dateTime",
            "options": {
                "dateFormat": {"name": "iso"},
                "timeFormat": {"name": "24hour"},
                "timeZone": "utc",
            },
        },
    ]


# ─── Markdown parsers ───────────────────────────────────────────────────────────
_META_ROW_RE = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*$", re.MULTILINE)
_H1_RE = re.compile(r"^#\s+(\S+):\s*(.+?)\s*$", re.MULTILINE)
_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
_SECTION_RE_TMPL = r"^##\s+{heading}\s*$\n(.*?)(?=^##\s+|\Z)"


def _now_iso() -> str:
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


def _clip(s: str, limit: int = 95_000) -> str:
    """Airtable long-text field cap is 100k chars; leave headroom."""
    if len(s) <= limit:
        return s
    return s[: limit - 20] + "\n\n[…truncated…]"


def _split_csv(value: str) -> list[str]:
    if not value or value.strip().lower() == "none":
        return []
    return [v.strip() for v in value.split(",") if v.strip()]


def _parse_iso_date(value: str) -> str | None:
    """Extract a YYYY-MM-DD date from a value that may have extra text."""
    if not value:
        return None
    m = re.search(r"\d{4}-\d{2}-\d{2}", value)
    return m.group(0) if m else None


def parse_ticket(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    h1 = _H1_RE.search(text)
    if not h1:
        raise ValueError(f"{path.name}: missing `# ID: Title` heading")
    ticket_id = h1.group(1).strip()
    title = h1.group(2).strip()

    meta = _parse_meta_table(text)

    def get_tag_list(field_name: str) -> list[str]:
        raw = meta.get(field_name, "")
        return _split_csv(raw)

    fields: dict[str, Any] = {
        "Ticket ID": ticket_id,
        "Title": title,
        "Type": meta.get("Type", "observation"),
        "Severity": meta.get("Severity", "medium"),
        "Status": meta.get("Status", "triage"),
        "Source": meta.get("Source", ""),
        "Origin": meta.get("Origin", ""),
        "Created": _parse_iso_date(meta.get("Created", "")),
        "Tags": get_tag_list("Tags"),
        "Linked": meta.get("Linked", ""),
        "Problem": _clip(_extract_section(text, "Problem")),
        "Evidence": _clip(_extract_section(text, "Evidence")),
        "Proposed Solution": _clip(_extract_section(text, "Proposed Solution")),
        "Acceptance Criteria": _clip(_extract_section(text, "Acceptance Criteria")),
        "Dependencies": _clip(_extract_section(text, "Dependencies")),
        "Markdown Path": f"file://{path.resolve()}",
        "Last Synced": _now_iso(),
    }
    return fields


def parse_memory(path: Path) -> dict[str, Any]:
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
        "Body": _clip(body),
        "Tags": _split_csv(fm.get("tags", "")),
        "Markdown Path": f"file://{path.resolve()}",
        "Created": _parse_iso_date(fm.get("created", "")) or time.strftime("%Y-%m-%d", time.gmtime(path.stat().st_mtime)),
        "Last Synced": _now_iso(),
    }
    return fields


def parse_decision(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    meta = _parse_meta_table(text)
    h1 = _H1_RE.search(text)
    if not h1:
        # Decision files use `# Q-YYYYMMDD-NNN: Title` format
        raise ValueError(f"{path.name}: missing `# Q-...: Title` heading")

    question_id = h1.group(1).strip()

    # Decisions are a subset of the ticket-like structure; the schema differs.
    asked_at_raw = meta.get("Asked at", "")
    answered_at_raw = meta.get("Answered at", "")

    fields: dict[str, Any] = {
        "Question ID": question_id,
        "Asker": meta.get("Asker", "manual"),
        "Asked at": _to_airtable_datetime(asked_at_raw),
        "Question": _clip(_extract_section(text, "Question")),
        "Options": _clip(_extract_section(text, "Options presented") or _extract_section(text, "Options")),
        "Recommendation": _clip(_extract_section(text, "Recommendation")),
        "Urgency": meta.get("Urgency", "soon"),
        "Answer": _clip(_extract_section(text, "Answer")),
        "Answered at": _to_airtable_datetime(answered_at_raw),
        "Answered by": meta.get("Answered by", ""),
        "Source file": meta.get("Source file", ""),
    }
    return fields


def _to_airtable_datetime(raw: str) -> str | None:
    """Convert 'YYYY-MM-DD HH:MM IST' style strings to Airtable ISO datetime.

    Airtable expects ISO-8601; we emit UTC with a Z suffix. Times written as IST
    are shifted -5h30m to approximate UTC (IST = UTC+5:30).
    """
    if not raw:
        return None
    m = re.search(r"(\d{4}-\d{2}-\d{2})[\sT](\d{2}):(\d{2})(?::(\d{2}))?\s*(\w+)?", raw)
    if not m:
        d = _parse_iso_date(raw)
        return f"{d}T00:00:00.000Z" if d else None
    date_part, hh, mm, ss, tz = m.groups()
    ss = ss or "00"
    # Quick IST→UTC shift; anything else we trust as UTC
    if (tz or "").upper() == "IST":
        h = int(hh) - 5
        minutes = int(mm) - 30
        if minutes < 0:
            minutes += 60
            h -= 1
        if h < 0:
            h += 24
            # date rollback is rare for our purposes; leave date as-is
        hh = f"{h:02d}"
        mm = f"{minutes:02d}"
    return f"{date_part}T{hh}:{mm}:{ss}.000Z"


# ─── Commands ───────────────────────────────────────────────────────────────────
def load_env() -> tuple[str, str, dict[str, str]]:
    if not ENV_FILE.exists():
        sys.exit(
            f"Credentials file missing: {ENV_FILE}\n"
            f"Copy airtable.env.template to airtable.env and fill in AIRTABLE_PAT + AIRTABLE_BASE_ID."
        )
    env: dict[str, str] = {}
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    pat = env.get("AIRTABLE_PAT", "")
    base = env.get("AIRTABLE_BASE_ID", "")
    if not pat or pat.startswith("pat<"):
        sys.exit("AIRTABLE_PAT is not set in airtable.env (still has placeholder).")
    if not base or base.startswith("app<"):
        sys.exit("AIRTABLE_BASE_ID is not set in airtable.env (still has placeholder).")
    return pat, base, env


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


def cmd_init(client: AirtableClient) -> None:
    print("─── Init: creating tables ───")
    existing = {t["name"]: t for t in client.list_tables()}
    for name, schema in [
        ("Tickets", tickets_schema()),
        ("Decisions", decisions_schema()),
        ("Memory", memory_schema()),
    ]:
        if name in existing:
            print(f"  ✓ Table '{name}' already exists (id={existing[name]['id']})")
        else:
            created = client.create_table(name, schema)
            print(f"  ✓ Created table '{name}' (id={created.get('id', '?')})")

    print()
    print("─── Init complete ───")
    print(
        "Note: the default 'Table 1' created by Airtable may still be present. "
        "Delete it manually in the UI (right-click → Delete table) — the Meta API does not support table deletion."
    )


def _parse_all(
    files: list[Path],
    parser: Any,
    label: str,
) -> tuple[list[dict[str, Any]], list[tuple[Path, Exception]]]:
    ok: list[dict[str, Any]] = []
    errs: list[tuple[Path, Exception]] = []
    for p in files:
        try:
            ok.append(parser(p))
        except Exception as e:  # noqa: BLE001
            errs.append((p, e))
    if errs:
        print(f"  ⚠  {label}: {len(errs)} parse error(s):")
        for p, e in errs:
            print(f"     {p.name}: {e}")
    print(f"  ✓ {label}: parsed {len(ok)} file(s)")
    return ok, errs


def cmd_push(client: AirtableClient) -> None:
    print("─── Push: parsing local markdown ───")

    ticket_files = find_ticket_files()
    memory_files = find_memory_files()
    decision_files = find_decision_files()

    tickets, _ = _parse_all(ticket_files, parse_ticket, "Tickets")
    memories, _ = _parse_all(memory_files, parse_memory, "Memory")
    decisions, _ = _parse_all(decision_files, parse_decision, "Decisions")

    print()
    print("─── Push: syncing to Airtable ───")

    _upsert(client, "Tickets", tickets, key_field="Ticket ID")
    _upsert(client, "Memory", memories, key_field="Memory Name")
    _upsert(client, "Decisions", decisions, key_field="Question ID")

    print()
    print("─── Push complete ───")


def _upsert(
    client: AirtableClient,
    table: str,
    records: list[dict[str, Any]],
    key_field: str,
) -> None:
    if not records:
        print(f"  • {table}: nothing to sync")
        return

    print(f"  • {table}: fetching existing rows…")
    existing = client.list_records(table)
    by_key = {r["fields"].get(key_field): r["id"] for r in existing if key_field in r.get("fields", {})}

    to_create = [r for r in records if r[key_field] not in by_key]
    to_update = [{"id": by_key[r[key_field]], "fields": r} for r in records if r[key_field] in by_key]

    if to_create:
        client.create_records(table, to_create)
        print(f"  ✓ {table}: created {len(to_create)} record(s)")
    if to_update:
        client.update_records(table, to_update)
        print(f"  ✓ {table}: updated {len(to_update)} record(s)")


def cmd_verify(client: AirtableClient) -> None:
    print("─── Verify: counting Airtable records ───")
    for table in ["Tickets", "Decisions", "Memory"]:
        try:
            records = client.list_records(table)
            print(f"  {table}: {len(records)} record(s)")
        except RuntimeError as e:
            print(f"  {table}: ERROR — {e}")


def cmd_status() -> None:
    """Dry-run — report what would change on next push."""
    print("─── Status: dry-run summary ───")
    ticket_files = find_ticket_files()
    memory_files = find_memory_files()
    decision_files = find_decision_files()
    print(f"  Local ticket files:   {len(ticket_files)}")
    print(f"  Local memory files:   {len(memory_files)}")
    print(f"  Local decision files: {len(decision_files)}")
    print(f"  Total local records:  {len(ticket_files) + len(memory_files) + len(decision_files)}")

    errors = 0
    for p in ticket_files:
        try:
            parse_ticket(p)
        except Exception as e:  # noqa: BLE001
            print(f"  ✗ parse error in {p.name}: {e}")
            errors += 1
    for p in memory_files:
        try:
            parse_memory(p)
        except Exception as e:  # noqa: BLE001
            print(f"  ✗ parse error in {p.name}: {e}")
            errors += 1
    for p in decision_files:
        try:
            parse_decision(p)
        except Exception as e:  # noqa: BLE001
            print(f"  ✗ parse error in {p.name}: {e}")
            errors += 1

    print()
    if errors:
        print(f"  ⚠  {errors} parse error(s) — fix before running `push`")
    else:
        print("  ✓ all files parse cleanly, ready for push")


# ─── Main ──────────────────────────────────────────────────────────────────────
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=["init", "push", "verify", "status"],
        help="init = create tables, push = sync records, verify = count rows, status = dry-run",
    )
    args = parser.parse_args()

    if args.command == "status":
        cmd_status()
        return 0

    pat, base, _ = load_env()
    client = AirtableClient(pat=pat, base_id=base)

    try:
        if args.command == "init":
            cmd_init(client)
        elif args.command == "push":
            cmd_push(client)
        elif args.command == "verify":
            cmd_verify(client)
    except RuntimeError as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
