#!/usr/bin/env python3
"""linear_sync.py — Local markdown → Linear mirror for the engagement ticket + memory + decisions system.

Local markdown files in the engagement root's tickets/, memory/, tickets/decisions/ are the
authoritative source of truth. This script pushes their state into a Linear workspace as
an optional team ticket board. Push-only in v1; Linear edits do not flow back — they will be
overwritten on the next commit. Document this clearly to teammates using Linear.

Commands:
    init     Create the team + workflow states + labels + engagement Project. Idempotent.
    push     Parse local markdown and upsert Issues into Linear. Idempotent by title prefix.
    verify   Count issues per label and report. Read-only.
    status   Show what would change on next push without touching Linear. Dry-run.

Usage:
    python3 linear_sync.py init
    python3 linear_sync.py push
    python3 linear_sync.py verify
    python3 linear_sync.py status

Credentials are loaded from tools/linear.env (gitignored — see linear.env.example).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from ticket_parsers import (
    DECISION_URGENCIES,
    ENGAGEMENT_ROOT,
    MEMORY_TYPES,
    TICKET_SEVERITIES,
    TICKET_STATUSES,
    TICKET_TYPES,
    find_decision_files,
    find_memory_files,
    find_ticket_files,
    parse_decision,
    parse_memory,
    parse_ticket,
)

# ─── Paths ──────────────────────────────────────────────────────────────────────
ENV_FILE = ENGAGEMENT_ROOT / "tools" / "linear.env"

# ─── Constants ──────────────────────────────────────────────────────────────────
LINEAR_API_URL = "https://api.linear.app/graphql"
LINEAR_DESC_LIMIT = 40_000   # Linear allows ~65K; we leave headroom
LINEAR_TITLE_LIMIT = 255

# Severity (critical|high|medium|low) → Linear priority (1|2|3|4)
SEVERITY_TO_PRIORITY = {"critical": 1, "high": 2, "medium": 3, "low": 4}
URGENCY_TO_PRIORITY = {"blocking": 1, "soon": 2, "whenever": 4}

# State strategy — two modes, selected via LINEAR_STATE_MODE in linear.env:
#
#   create (default) — add 6 repo-mind-specific workflow states to the team.
#                      Gives clean semantic separation but clutters the team's
#                      board if it already has other states.
#
#   reuse            — map repo-mind's 6 statuses onto the team's existing Linear
#                      default states. No new states created. Some statuses share
#                      a Linear state (in-review + in-progress both → In Progress).
#
# Each entry: (state_name, linear_type, position, color). The tuple values beyond
# state_name are used only in `create` mode when adding the state.
STATUS_TO_STATE_CREATE = {
    "triage":      ("Triage",      "triage",     0, "#e85d75"),
    "ready":       ("Ready",       "unstarted",  1, "#5e6ad2"),
    "in-progress": ("In Progress", "started",    2, "#f2c94c"),
    "in-review":   ("In Review",   "started",    3, "#26b5ce"),
    "resolved":    ("Resolved",    "completed",  4, "#4cb782"),
    "closed":      ("Closed",      "canceled",   5, "#95a2b3"),
}

# Reuse mode: map onto Linear's 5 default states (Backlog, Todo, In Progress, Done,
# Canceled). 'in-review' collapses to 'In Progress'.
STATUS_TO_STATE_REUSE = {
    "triage":      ("Backlog",     "backlog",    0, "#bec2c8"),
    "ready":       ("Todo",        "unstarted",  1, "#e2e2e2"),
    "in-progress": ("In Progress", "started",    2, "#f2c94c"),
    "in-review":   ("In Progress", "started",    2, "#f2c94c"),
    "resolved":    ("Done",        "completed",  3, "#5e6ad2"),
    "closed":      ("Canceled",    "canceled",   4, "#95a2b3"),
}

# Selected at runtime by cmd_init / push based on env['LINEAR_STATE_MODE'].
# Default: create (back-compat with earlier docs). Tests set LINEAR_STATE_MODE=reuse.
STATUS_TO_STATE = STATUS_TO_STATE_CREATE


def _select_state_map(env: dict[str, str]) -> dict[str, tuple[str, str, int, str]]:
    mode = (env.get("LINEAR_STATE_MODE") or "create").lower()
    return STATUS_TO_STATE_REUSE if mode == "reuse" else STATUS_TO_STATE_CREATE

# Type labels (one per ticket type) + decision/memory meta-types.
TYPE_LABELS = {f"type:{t}": "#5e6ad2" for t in TICKET_TYPES}
TYPE_LABELS["type:decision"] = "#e8a33d"
TYPE_LABELS["type:memory"] = "#8fbcd4"

# Memory-kind labels (cross-cut with type:memory)
MEMORY_KIND_LABELS = {f"mem:{k}": "#8fbcd4" for k in MEMORY_TYPES}

ALL_LABEL_COLORS = {**TYPE_LABELS, **MEMORY_KIND_LABELS}


# ─── Linear client (stdlib urllib over GraphQL) ─────────────────────────────────
class LinearError(RuntimeError):
    pass


class LinearClient:
    """Minimal GraphQL client against Linear. No SDK dependency.

    Personal API key auth: `Authorization: <KEY>` (no Bearer prefix — Linear-specific).
    Rate-limited to ~20 req/sec with a tiny courtesy pause; the hard cap is 5000/hour.
    """

    RATE_DELAY = 0.05  # 20 req/sec cap

    def __init__(self, api_key: str):
        self.api_key = api_key
        self._last_call = 0.0

    def _wait(self) -> None:
        elapsed = time.time() - self._last_call
        if elapsed < self.RATE_DELAY:
            time.sleep(self.RATE_DELAY - elapsed)
        self._last_call = time.time()

    def graphql(self, query: str, variables: dict | None = None) -> dict:
        self._wait()
        body = json.dumps({"query": query, "variables": variables or {}}).encode()
        req = urllib.request.Request(LINEAR_API_URL, data=body, method="POST")
        req.add_header("Authorization", self.api_key)
        req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                payload = json.loads(resp.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors="replace") if e.fp else ""
            raise LinearError(f"Linear HTTP {e.code} {e.reason}: {err_body}") from e
        except urllib.error.URLError as e:
            raise LinearError(f"Linear network error: {e}") from e
        if payload.get("errors"):
            raise LinearError(f"Linear GraphQL errors: {json.dumps(payload['errors'], indent=2)}")
        return payload.get("data", {})


# ─── GraphQL queries / mutations ────────────────────────────────────────────────
Q_VIEWER = "query { viewer { id name email } }"

Q_TEAMS = "query { teams { nodes { id name key } } }"

M_TEAM_CREATE = """
mutation TeamCreate($input: TeamCreateInput!) {
  teamCreate(input: $input) {
    success
    team { id name key }
  }
}
"""

Q_STATES = """
query WorkflowStates($teamId: ID!) {
  workflowStates(filter: { team: { id: { eq: $teamId } } }) {
    nodes { id name type position }
  }
}
"""

M_STATE_CREATE = """
mutation WorkflowStateCreate($input: WorkflowStateCreateInput!) {
  workflowStateCreate(input: $input) {
    success
    workflowState { id name type position }
  }
}
"""

Q_LABELS = """
query IssueLabels($teamId: ID!) {
  issueLabels(filter: { team: { id: { eq: $teamId } } }) {
    nodes { id name color }
  }
}
"""

M_LABEL_CREATE = """
mutation IssueLabelCreate($input: IssueLabelCreateInput!) {
  issueLabelCreate(input: $input) {
    success
    issueLabel { id name color }
  }
}
"""

Q_PROJECTS = """
query Projects($teamId: ID!) {
  projects(filter: { accessibleTeams: { some: { id: { eq: $teamId } } } }) {
    nodes { id name }
  }
}
"""

M_PROJECT_CREATE = """
mutation ProjectCreate($input: ProjectCreateInput!) {
  projectCreate(input: $input) {
    success
    project { id name }
  }
}
"""

Q_ISSUES_BY_TITLE_PREFIX = """
query IssuesByTitlePrefix($teamId: ID!, $prefix: String!) {
  issues(
    filter: { team: { id: { eq: $teamId } }, title: { startsWith: $prefix } }
    first: 50
  ) {
    nodes { id title }
  }
}
"""

Q_ISSUES_COUNT_BY_LABEL = """
query IssueCount($teamId: ID!, $labelName: String!) {
  issues(filter: {
    team: { id: { eq: $teamId } }
    labels: { some: { name: { eq: $labelName } } }
  }) {
    nodes { id }
  }
}
"""

M_ISSUE_CREATE = """
mutation IssueCreate($input: IssueCreateInput!) {
  issueCreate(input: $input) {
    success
    issue { id identifier title }
  }
}
"""

M_ISSUE_UPDATE = """
mutation IssueUpdate($id: String!, $input: IssueUpdateInput!) {
  issueUpdate(id: $id, input: $input) {
    success
    issue { id identifier title }
  }
}
"""


# ─── Environment + auth ─────────────────────────────────────────────────────────
def load_env() -> dict[str, str]:
    if not ENV_FILE.exists():
        sys.exit(
            f"Credentials file missing: {ENV_FILE}\n"
            f"Copy linear.env.example to linear.env and fill in LINEAR_API_KEY + LINEAR_TEAM_KEY."
        )
    env: dict[str, str] = {}
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    key = env.get("LINEAR_API_KEY", "")
    team_key = env.get("LINEAR_TEAM_KEY", "")
    if not key or key.startswith("lin_api_<"):
        sys.exit("LINEAR_API_KEY is not set in linear.env (still has placeholder).")
    if not team_key or team_key.startswith("<"):
        sys.exit("LINEAR_TEAM_KEY is not set in linear.env (still has placeholder).")
    return env


def engagement_project_name(env: dict[str, str]) -> str:
    """Pick a Linear Project name for the current engagement.

    Priority order: LINEAR_PROJECT_NAME env var → cwd basename → engagement root basename.
    """
    override = env.get("LINEAR_PROJECT_NAME") or os.environ.get("LINEAR_PROJECT_NAME")
    if override:
        return override
    cwd_base = Path.cwd().name
    if cwd_base and cwd_base not in ("tools", "tickets", "memory"):
        return cwd_base
    return ENGAGEMENT_ROOT.name


# ─── Helpers: look-ups ──────────────────────────────────────────────────────────
def get_team_id(client: LinearClient, team_key: str) -> str | None:
    teams = client.graphql(Q_TEAMS)["teams"]["nodes"]
    for t in teams:
        if t["key"] == team_key:
            return t["id"]
    return None


def get_states_by_name(client: LinearClient, team_id: str) -> dict[str, str]:
    nodes = client.graphql(Q_STATES, {"teamId": team_id})["workflowStates"]["nodes"]
    return {n["name"]: n["id"] for n in nodes}


def get_labels_by_name(client: LinearClient, team_id: str) -> dict[str, str]:
    nodes = client.graphql(Q_LABELS, {"teamId": team_id})["issueLabels"]["nodes"]
    return {n["name"]: n["id"] for n in nodes}


def get_projects_by_name(client: LinearClient, team_id: str) -> dict[str, str]:
    nodes = client.graphql(Q_PROJECTS, {"teamId": team_id})["projects"]["nodes"]
    return {n["name"]: n["id"] for n in nodes}


# ─── Init ──────────────────────────────────────────────────────────────────────
def cmd_init(client: LinearClient, env: dict[str, str]) -> None:
    team_key = env["LINEAR_TEAM_KEY"]
    team_name = env.get("LINEAR_TEAM_NAME", "repo-mind")
    print(f"─── Init: ensuring Linear team '{team_name}' ({team_key}) exists ───")

    team_id = get_team_id(client, team_key)
    if team_id:
        print(f"  ✓ Team {team_key} exists (id={team_id})")
    else:
        resp = client.graphql(M_TEAM_CREATE, {
            "input": {"key": team_key, "name": team_name}
        })
        team = resp["teamCreate"]["team"]
        team_id = team["id"]
        print(f"  ✓ Created team {team_key} (id={team_id})")

    print()
    state_map = _select_state_map(env)
    mode = (env.get("LINEAR_STATE_MODE") or "create").lower()
    print(f"─── Init: workflow states (mode={mode}) ───")
    existing_states = get_states_by_name(client, team_id)
    if mode == "reuse":
        # Verify that each target state already exists (we don't create anything in reuse mode).
        needed = {name for (name, _, _, _) in state_map.values()}
        missing = [n for n in needed if n not in existing_states]
        if missing:
            print(f"  ⚠  Reuse mode but missing state(s) in team: {missing}")
            print(f"     Existing states: {sorted(existing_states.keys())}")
            print(f"     Tell the user to create the missing state(s) in Linear, or switch LINEAR_STATE_MODE=create.")
        else:
            print(f"  ✓ All {len(needed)} target state(s) exist in team — nothing to create")
    else:
        # create mode — add any state that's missing by name.
        for status_key, (name, state_type, position, color) in state_map.items():
            if name in existing_states:
                print(f"  ✓ State '{name}' exists")
                continue
            resp = client.graphql(M_STATE_CREATE, {
                "input": {
                    "teamId": team_id,
                    "name": name,
                    "type": state_type,
                    "position": float(position),
                    "color": color,
                }
            })
            print(f"  ✓ Created state '{name}' ({state_type}) id={resp['workflowStateCreate']['workflowState']['id']}")

    print()
    print("─── Init: labels ───")
    existing_labels = get_labels_by_name(client, team_id)
    for label_name, color in ALL_LABEL_COLORS.items():
        if label_name in existing_labels:
            continue
        client.graphql(M_LABEL_CREATE, {
            "input": {"teamId": team_id, "name": label_name, "color": color}
        })
        print(f"  ✓ Created label '{label_name}'")

    print()
    print("─── Init: engagement Project ───")
    project_name = engagement_project_name(env)
    existing_projects = get_projects_by_name(client, team_id)
    if project_name in existing_projects:
        print(f"  ✓ Project '{project_name}' exists (id={existing_projects[project_name]})")
    else:
        resp = client.graphql(M_PROJECT_CREATE, {
            "input": {
                "name": project_name,
                "teamIds": [team_id],
                "description": f"Engagement {project_name} — auto-created by repo-mind linear_sync.",
            }
        })
        print(f"  ✓ Created project '{project_name}' (id={resp['projectCreate']['project']['id']})")

    print()
    print("─── Init complete ───")
    print(f"Workspace ready. Issues will land in team '{team_name}' ({team_key}), project '{project_name}'.")


# ─── Push ──────────────────────────────────────────────────────────────────────
def _clip_title(s: str) -> str:
    return s if len(s) <= LINEAR_TITLE_LIMIT else s[: LINEAR_TITLE_LIMIT - 3] + "..."


def _clip_description(s: str) -> str:
    if len(s) <= LINEAR_DESC_LIMIT:
        return s
    return s[: LINEAR_DESC_LIMIT - 25] + "\n\n[…description truncated…]"


def _build_ticket_description(fields: dict[str, Any]) -> str:
    parts: list[str] = []
    meta_lines = []
    for key in ("Type", "Severity", "Status", "Source", "Origin", "Created", "Tags", "Linked"):
        val = fields.get(key)
        if isinstance(val, list):
            val = ", ".join(val) if val else ""
        if val:
            meta_lines.append(f"**{key}:** {val}")
    if meta_lines:
        parts.append("\n".join(meta_lines))

    for section in ("Problem", "Evidence", "Proposed Solution", "Acceptance Criteria", "Dependencies"):
        body = fields.get(section, "")
        if body:
            parts.append(f"## {section}\n\n{body}")

    path = fields.get("Markdown Path")
    if path:
        parts.append(f"---\n*Source: [{path}]({path})*")

    return _clip_description("\n\n".join(parts))


def _build_decision_description(fields: dict[str, Any]) -> str:
    parts: list[str] = []
    meta_lines = []
    for key in ("Asker", "Asked at", "Urgency", "Answered by", "Answered at"):
        val = fields.get(key)
        if val:
            meta_lines.append(f"**{key}:** {val}")
    if meta_lines:
        parts.append("\n".join(meta_lines))

    for section in ("Question", "Options", "Recommendation", "Answer"):
        body = fields.get(section, "")
        if body:
            parts.append(f"## {section}\n\n{body}")

    src = fields.get("Source file")
    if src:
        parts.append(f"---\n*Source: {src}*")

    return _clip_description("\n\n".join(parts))


def _build_memory_description(fields: dict[str, Any]) -> str:
    parts: list[str] = []
    desc = fields.get("Description")
    if desc:
        parts.append(f"*{desc}*")

    meta_lines = []
    for key in ("Type", "Scope", "Tags", "Created"):
        val = fields.get(key)
        if isinstance(val, list):
            val = ", ".join(val) if val else ""
        if val:
            meta_lines.append(f"**{key}:** {val}")
    if meta_lines:
        parts.append("\n".join(meta_lines))

    body = fields.get("Body", "")
    if body:
        parts.append(body)

    path = fields.get("Markdown Path")
    if path:
        parts.append(f"---\n*Source: [{path}]({path})*")

    return _clip_description("\n\n".join(parts))


def _ticket_input(
    fields: dict[str, Any],
    team_id: str,
    project_id: str,
    states: dict[str, str],
    labels: dict[str, str],
    state_map: dict[str, tuple[str, str, int, str]],
) -> dict[str, Any]:
    title = _clip_title(f"[{fields['Ticket ID']}] {fields['Title']}")
    state_name = state_map.get(fields.get("Status", "triage"), state_map["triage"])[0]
    state_id = states.get(state_name)
    priority = SEVERITY_TO_PRIORITY.get(fields.get("Severity", "medium"), 3)

    label_ids: list[str] = []
    type_label = f"type:{fields.get('Type', 'observation')}"
    if type_label in labels:
        label_ids.append(labels[type_label])
    for tag in fields.get("Tags", []) or []:
        if tag in labels:
            label_ids.append(labels[tag])

    payload: dict[str, Any] = {
        "title": title,
        "description": _build_ticket_description(fields),
        "teamId": team_id,
        "projectId": project_id,
        "priority": priority,
        "labelIds": label_ids,
    }
    if state_id:
        payload["stateId"] = state_id
    return payload


def _decision_input(
    fields: dict[str, Any],
    team_id: str,
    project_id: str,
    states: dict[str, str],
    labels: dict[str, str],
    state_map: dict[str, tuple[str, str, int, str]],
) -> dict[str, Any]:
    title = _clip_title(f"[{fields['Question ID']}] {fields.get('Question', '')[:200]}")
    answered = bool((fields.get("Answer") or "").strip())
    # Route through the same mode-aware map as tickets: answered → resolved, unanswered → in-progress.
    state_name = state_map["resolved" if answered else "in-progress"][0]
    state_id = states.get(state_name)
    priority = URGENCY_TO_PRIORITY.get(fields.get("Urgency", "soon"), 2)

    label_ids: list[str] = []
    if "type:decision" in labels:
        label_ids.append(labels["type:decision"])

    payload: dict[str, Any] = {
        "title": title,
        "description": _build_decision_description(fields),
        "teamId": team_id,
        "projectId": project_id,
        "priority": priority,
        "labelIds": label_ids,
    }
    if state_id:
        payload["stateId"] = state_id
    return payload


def _memory_input(
    fields: dict[str, Any],
    team_id: str,
    project_id: str,
    states: dict[str, str],
    labels: dict[str, str],
    state_map: dict[str, tuple[str, str, int, str]],
) -> dict[str, Any]:
    title = _clip_title(f"[MEM/{fields['Memory Name']}] {fields.get('Description', '')[:200]}")
    # Memory default: the "ready" equivalent under the current state_map.
    state_id = states.get(state_map["ready"][0])
    label_ids: list[str] = []
    if "type:memory" in labels:
        label_ids.append(labels["type:memory"])
    kind = f"mem:{fields.get('Type', 'project')}"
    if kind in labels:
        label_ids.append(labels[kind])
    for tag in fields.get("Tags", []) or []:
        if tag in labels:
            label_ids.append(labels[tag])

    payload: dict[str, Any] = {
        "title": title,
        "description": _build_memory_description(fields),
        "teamId": team_id,
        "projectId": project_id,
        "priority": 0,
        "labelIds": label_ids,
    }
    if state_id:
        payload["stateId"] = state_id
    return payload


def _upsert_issue(
    client: LinearClient,
    team_id: str,
    title_prefix: str,
    payload: dict[str, Any],
) -> tuple[str, str]:
    """Upsert by title prefix. Returns (action, issue_identifier) where action∈{created,updated}."""
    resp = client.graphql(Q_ISSUES_BY_TITLE_PREFIX, {"teamId": team_id, "prefix": title_prefix})
    existing = resp["issues"]["nodes"]
    if existing:
        issue_id = existing[0]["id"]
        # On update, omit teamId (Linear rejects it)
        update_payload = {k: v for k, v in payload.items() if k != "teamId"}
        client.graphql(M_ISSUE_UPDATE, {"id": issue_id, "input": update_payload})
        return ("updated", existing[0].get("title", title_prefix))
    resp = client.graphql(M_ISSUE_CREATE, {"input": payload})
    issue = resp["issueCreate"]["issue"]
    return ("created", issue.get("identifier", "?"))


def cmd_push(client: LinearClient, env: dict[str, str]) -> None:
    team_key = env["LINEAR_TEAM_KEY"]
    team_id = get_team_id(client, team_key)
    if not team_id:
        sys.exit(f"Team {team_key} not found in Linear — run `init` first.")

    states = get_states_by_name(client, team_id)
    labels = get_labels_by_name(client, team_id)
    projects = get_projects_by_name(client, team_id)
    state_map = _select_state_map(env)

    project_name = engagement_project_name(env)
    project_id = projects.get(project_name)
    if not project_id:
        sys.exit(f"Project '{project_name}' not found in team {team_key} — run `init` first, or set LINEAR_PROJECT_NAME.")

    print(f"─── Push: team={team_key} project='{project_name}' state_mode={(env.get('LINEAR_STATE_MODE') or 'create')} ───")
    created = 0
    updated = 0
    errors: list[str] = []

    # Tickets
    for p in find_ticket_files():
        try:
            fields = parse_ticket(p, clip_limit=LINEAR_DESC_LIMIT)
            payload = _ticket_input(fields, team_id, project_id, states, labels, state_map)
            action, ident = _upsert_issue(client, team_id, f"[{fields['Ticket ID']}]", payload)
            if action == "created":
                created += 1
                print(f"  + {ident}: {fields['Title']}")
            else:
                updated += 1
        except Exception as e:  # noqa: BLE001
            errors.append(f"ticket {p.name}: {e}")

    # Decisions
    for p in find_decision_files():
        try:
            fields = parse_decision(p, clip_limit=LINEAR_DESC_LIMIT)
            payload = _decision_input(fields, team_id, project_id, states, labels, state_map)
            action, ident = _upsert_issue(client, team_id, f"[{fields['Question ID']}]", payload)
            if action == "created":
                created += 1
                print(f"  + {ident}: {fields['Question ID']}")
            else:
                updated += 1
        except Exception as e:  # noqa: BLE001
            errors.append(f"decision {p.name}: {e}")

    # Memory
    for p in find_memory_files():
        try:
            fields = parse_memory(p, clip_limit=LINEAR_DESC_LIMIT)
            payload = _memory_input(fields, team_id, project_id, states, labels, state_map)
            action, ident = _upsert_issue(client, team_id, f"[MEM/{fields['Memory Name']}]", payload)
            if action == "created":
                created += 1
                print(f"  + {ident}: MEM/{fields['Memory Name']}")
            else:
                updated += 1
        except Exception as e:  # noqa: BLE001
            errors.append(f"memory {p.name}: {e}")

    print()
    print(f"─── Push complete: {created} created, {updated} updated, {len(errors)} error(s) ───")
    for err in errors:
        print(f"  ✗ {err}")
    if errors:
        sys.exit(1)


# ─── Verify ────────────────────────────────────────────────────────────────────
def cmd_verify(client: LinearClient, env: dict[str, str]) -> None:
    team_key = env["LINEAR_TEAM_KEY"]
    team_id = get_team_id(client, team_key)
    if not team_id:
        sys.exit(f"Team {team_key} not found in Linear.")

    print(f"─── Verify: team={team_key} ───")
    # Count issues per top-level label category.
    for label in ["type:bug", "type:finding", "type:observation", "type:question",
                  "type:decision", "type:memory"]:
        try:
            nodes = client.graphql(Q_ISSUES_COUNT_BY_LABEL, {"teamId": team_id, "labelName": label})["issues"]["nodes"]
            print(f"  {label}: {len(nodes)} issue(s)")
        except LinearError as e:
            print(f"  {label}: ERROR — {e}")


# ─── Status (dry-run, no Linear access) ────────────────────────────────────────
def cmd_status() -> None:
    """Dry-run — report what would change on next push."""
    print("─── Status: dry-run summary ───")
    ticket_files = find_ticket_files()
    memory_files = find_memory_files()
    decision_files = find_decision_files()
    print(f"  Local ticket files:   {len(ticket_files)}")
    print(f"  Local memory files:   {len(memory_files)}")
    print(f"  Local decision files: {len(decision_files)}")
    print(f"  Total records:        {len(ticket_files) + len(memory_files) + len(decision_files)}")

    errors = 0
    for p in ticket_files:
        try:
            parse_ticket(p, clip_limit=LINEAR_DESC_LIMIT)
        except Exception as e:  # noqa: BLE001
            print(f"  ✗ parse error in {p.name}: {e}")
            errors += 1
    for p in memory_files:
        try:
            parse_memory(p, clip_limit=LINEAR_DESC_LIMIT)
        except Exception as e:  # noqa: BLE001
            print(f"  ✗ parse error in {p.name}: {e}")
            errors += 1
    for p in decision_files:
        try:
            parse_decision(p, clip_limit=LINEAR_DESC_LIMIT)
        except Exception as e:  # noqa: BLE001
            print(f"  ✗ parse error in {p.name}: {e}")
            errors += 1

    print()
    if errors:
        print(f"  ⚠  {errors} parse error(s) — fix before running `push`")
        sys.exit(1)
    print("  ✓ all files parse cleanly, ready for push")


# ─── Main ──────────────────────────────────────────────────────────────────────
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=["init", "push", "verify", "status"],
        help="init = team/states/labels/project, push = sync issues, verify = count, status = dry-run",
    )
    args = parser.parse_args()

    if args.command == "status":
        cmd_status()
        return 0

    env = load_env()
    client = LinearClient(api_key=env["LINEAR_API_KEY"])

    try:
        if args.command == "init":
            cmd_init(client, env)
        elif args.command == "push":
            cmd_push(client, env)
        elif args.command == "verify":
            cmd_verify(client, env)
    except LinearError as e:
        print(f"\n✗ Linear error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
