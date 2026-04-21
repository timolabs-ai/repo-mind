#!/usr/bin/env python3
"""kb-mcp-server.py — MCP stdio server exposing the KB to Claude Code, Codex, and peers.

Stack-agnostic. Reads `registry/*.json`, `graphs/*.json`, and prose files under `traces/`
`patterns/` `annotations/`, and answers structured queries. Works against any engagement
that follows the SCHEMA.md shape shipped in this template.

9 query tools + 1 health tool + 2 feedback tools.

Wire up via MCP config (`.mcp.json` at project root):

    {
      "mcpServers": {
        "kb": {
          "command": "python3",
          "args": ["ai_knowledge_base/scripts/kb-mcp-server.py"]
        }
      }
    }

Each tool description starts with the `_KB_USAGE_PREAMBLE` — baked-in nudge to call
minimal queries first and escalate only when needed.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
KB_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = KB_DIR.parent
FEEDBACK_FILE = KB_DIR / "feedback.jsonl"

_KB_USAGE_PREAMBLE = (
    "[KB tool] Consult the KB before grepping. Prefer minimal detail first; "
    "escalate to full records only when the summary is insufficient. Cite "
    "`file.ext:LINE-LINE` for any claim derived from the KB."
)


# ─── stdio JSON-RPC framing (hand-written; no MCP SDK required) ────────────────
def read_message() -> dict | None:
    """Read one JSON-RPC message from stdin."""
    hdr = sys.stdin.buffer.readline()
    if not hdr:
        return None
    hdr_str = hdr.decode("utf-8", errors="replace").strip()
    if not hdr_str:
        return None
    m = re.match(r"Content-Length:\s*(\d+)", hdr_str, re.IGNORECASE)
    if not m:
        # No length header — try JSON-lines fallback (some harnesses)
        try:
            return json.loads(hdr_str)
        except json.JSONDecodeError:
            return None
    length = int(m.group(1))
    # skip blank line after headers
    sys.stdin.buffer.readline()
    body = sys.stdin.buffer.read(length)
    try:
        return json.loads(body)
    except json.JSONDecodeError:
        return None


def send_message(msg: dict) -> None:
    body = json.dumps(msg).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(body)}\r\n\r\n".encode("utf-8"))
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()


def send_result(req_id, result):
    send_message({"jsonrpc": "2.0", "id": req_id, "result": result})


def send_error(req_id, code: int, message: str):
    send_message({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})


# ─── KB file loaders ───────────────────────────────────────────────────────────
def load_json(rel: str) -> dict:
    path = KB_DIR / rel
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        return {"_error": f"parse error in {rel}: {e}"}


def load_text(rel: str) -> str:
    path = KB_DIR / rel
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


# ─── Feedback logging (append-only) ────────────────────────────────────────────
def log_feedback(tool: str, query: str, found: bool, count: int = 0, note: str = "") -> None:
    entry = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "kind": "useful" if found else "missing",
        "tool": tool,
        "query": query[:200],
        "count": count,
        "note": note[:200],
    }
    try:
        with FEEDBACK_FILE.open("a") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception:
        pass  # never let logging failure break a tool response


# ─── Tool implementations ──────────────────────────────────────────────────────
def _search_records(records: list[dict], keyword: str, fields: list[str]) -> list[dict]:
    """Case-insensitive substring match across the listed fields."""
    kw = keyword.lower()
    out = []
    for r in records:
        for f in fields:
            v = r.get(f, "")
            if isinstance(v, str) and kw in v.lower():
                out.append(r)
                break
    return out


def kb_search(keyword: str, limit: int = 10) -> dict:
    """Global keyword search across every registry file."""
    results = {"endpoints": [], "entities": [], "services": [], "queries": [], "config": []}
    endpoints = load_json("registry/endpoints.json").get("modules") or []
    for m in endpoints:
        for ep in (m.get("endpoints") or []):
            if any(keyword.lower() in str(ep.get(f, "")).lower() for f in ("path", "handler", "module")):
                results["endpoints"].append({"module": m.get("name", ""), **ep})
    for key, registry_file, top_key, search_fields in [
        ("entities", "registry/entities.json", "entities", ["name", "table"]),
        ("services", "registry/services.json", "services", ["name", "interface", "implementation"]),
        ("config", "registry/config-map.json", "properties", ["key", "description"]),
    ]:
        d = load_json(registry_file)
        results[key] = _search_records(d.get(top_key) or [], keyword, search_fields)[:limit]
    # queries — flatten across modules
    qd = load_json("registry/queries.json").get("modules") or []
    q_hits = []
    for mod in qd:
        for q in mod.get("queries") or []:
            if any(keyword.lower() in str(q.get(f, "")).lower() for f in ("name", "entity")):
                q_hits.append({"module": mod.get("name", ""), **q})
    results["queries"] = q_hits[:limit]
    # clip everything else
    for k in ("endpoints", "entities", "services", "config"):
        results[k] = results[k][:limit]
    total = sum(len(v) for v in results.values())
    log_feedback("kb_search", keyword, total > 0, total)
    return {"query": keyword, "total_hits": total, "results": results}


def kb_find_endpoint(query: str) -> dict:
    endpoints_doc = load_json("registry/endpoints.json")
    modules = endpoints_doc.get("modules") or []
    hits = []
    for m in modules:
        for ep in m.get("endpoints") or []:
            for f in ("path", "handler"):
                if query.lower() in str(ep.get(f, "")).lower():
                    hits.append({"module": m.get("name", ""), **ep})
                    break
    log_feedback("kb_find_endpoint", query, bool(hits), len(hits))
    return {"query": query, "hits": hits}


def kb_find_entity(query: str) -> dict:
    ents = load_json("registry/entities.json").get("entities") or []
    hits = _search_records(ents, query, ["name", "table"])
    log_feedback("kb_find_entity", query, bool(hits), len(hits))
    return {"query": query, "hits": hits}


def kb_find_service(query: str) -> dict:
    svcs = load_json("registry/services.json").get("services") or []
    hits = _search_records(svcs, query, ["name", "interface", "implementation"])
    log_feedback("kb_find_service", query, bool(hits), len(hits))
    return {"query": query, "hits": hits}


def kb_find_query(query: str) -> dict:
    qd = load_json("registry/queries.json").get("modules") or []
    hits = []
    for mod in qd:
        for q in mod.get("queries") or []:
            if any(query.lower() in str(q.get(f, "")).lower() for f in ("name", "entity")):
                hits.append({"module": mod.get("name", ""), **q})
    log_feedback("kb_find_query", query, bool(hits), len(hits))
    return {"query": query, "hits": hits}


def kb_get_pattern(pattern_name: str) -> dict:
    rel = f"patterns/{pattern_name}.md" if not pattern_name.endswith(".md") else f"patterns/{pattern_name}"
    body = load_text(rel)
    log_feedback("kb_get_pattern", pattern_name, bool(body))
    if not body:
        available = [p.name for p in (KB_DIR / "patterns").glob("*.md") if p.name != "README.md"] if (KB_DIR / "patterns").exists() else []
        return {"found": False, "available_patterns": available}
    return {"found": True, "pattern": pattern_name, "body": body}


def kb_get_trace(trace_name: str) -> dict:
    rel = f"traces/{trace_name}.md" if not trace_name.endswith(".md") else f"traces/{trace_name}"
    body = load_text(rel)
    log_feedback("kb_get_trace", trace_name, bool(body))
    if not body:
        available = [p.name for p in (KB_DIR / "traces").glob("*.md") if p.name != "README.md"] if (KB_DIR / "traces").exists() else []
        return {"found": False, "available_traces": available}
    return {"found": True, "trace": trace_name, "body": body}


def kb_get_gotchas(topic: str = "") -> dict:
    body = load_text("annotations/gotchas.md")
    if not topic:
        log_feedback("kb_get_gotchas", "", bool(body))
        return {"topic": "", "body": body}
    # Extract sections whose heading contains the topic keyword.
    sections = re.split(r"^## ", body, flags=re.MULTILINE)
    hits = [f"## {s.strip()}" for s in sections[1:] if topic.lower() in s.lower()]
    log_feedback("kb_get_gotchas", topic, bool(hits), len(hits))
    return {"topic": topic, "matching_sections": hits}


def kb_graph(name: str) -> dict:
    """Load a graph JSON from graphs/<name>.json."""
    rel = f"graphs/{name}.json" if not name.endswith(".json") else f"graphs/{name}"
    d = load_json(rel)
    if not d:
        available = [p.name for p in (KB_DIR / "graphs").glob("*.json")] if (KB_DIR / "graphs").exists() else []
        log_feedback("kb_graph", name, False, 0)
        return {"found": False, "available_graphs": available}
    log_feedback("kb_graph", name, True, len(d.get("nodes", [])))
    return {"found": True, "graph": name, "nodes": d.get("nodes", []), "edges": d.get("edges", [])}


def kb_health() -> dict:
    """KB freshness + coverage snapshot. Safe to call liberally."""
    out = {"registry": {}, "graphs": {}, "prose": {}, "feedback": {}}
    reg_dir = KB_DIR / "registry"
    if reg_dir.exists():
        for f in sorted(reg_dir.glob("*.json")):
            d = load_json(f"registry/{f.name}")
            out["registry"][f.name] = {
                "generated": (d.get("_meta") or {}).get("generated", "?"),
                "totals": (d.get("_meta") or {}).get("totals", {}),
            }
    g_dir = KB_DIR / "graphs"
    if g_dir.exists():
        for f in sorted(g_dir.glob("*.json")):
            d = load_json(f"graphs/{f.name}")
            out["graphs"][f.name] = {
                "generated": (d.get("_meta") or {}).get("generated", "?"),
                "nodes": len(d.get("nodes", [])),
                "edges": len(d.get("edges", [])),
            }
    for sub in ("traces", "patterns", "annotations", "raw"):
        d = KB_DIR / sub
        if d.exists():
            out["prose"][sub] = sum(
                1 for _ in d.rglob("*") if _.is_file() and _.name != "README.md"
            )
    if FEEDBACK_FILE.exists():
        out["feedback"]["entries"] = sum(1 for _ in FEEDBACK_FILE.read_text().splitlines() if _.strip())
    return out


def kb_feedback(tool: str, query: str, useful: bool, note: str = "") -> dict:
    """Explicitly record a feedback signal (in addition to the implicit logging)."""
    log_feedback(tool, query, useful, 0, note)
    return {"logged": True}


# ─── Tool registry for MCP ─────────────────────────────────────────────────────
TOOLS = [
    {
        "name": "kb_search",
        "description": f"{_KB_USAGE_PREAMBLE} Global keyword search across endpoints / entities / services / queries / config. Start here for open-ended questions.",
        "inputSchema": {"type": "object", "properties": {"keyword": {"type": "string"}, "limit": {"type": "integer", "default": 10}}, "required": ["keyword"]},
    },
    {
        "name": "kb_find_endpoint",
        "description": f"{_KB_USAGE_PREAMBLE} Find HTTP/API handlers by path, handler name, or controller. Returns file:LINE for each hit.",
        "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    },
    {
        "name": "kb_find_entity",
        "description": f"{_KB_USAGE_PREAMBLE} Find a data entity by class name or table / collection name.",
        "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    },
    {
        "name": "kb_find_service",
        "description": f"{_KB_USAGE_PREAMBLE} Find a service by name, interface, or implementation — returns dependencies and methods.",
        "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    },
    {
        "name": "kb_find_query",
        "description": f"{_KB_USAGE_PREAMBLE} Find named SQL/ORM/NoSQL queries by name or entity.",
        "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
    },
    {
        "name": "kb_get_pattern",
        "description": f"{_KB_USAGE_PREAMBLE} Fetch a canonical code pattern (controller-pattern, service-pattern, etc.) to copy from.",
        "inputSchema": {"type": "object", "properties": {"pattern_name": {"type": "string"}}, "required": ["pattern_name"]},
    },
    {
        "name": "kb_get_trace",
        "description": f"{_KB_USAGE_PREAMBLE} Fetch an end-to-end flow trace (request path walked through the codebase).",
        "inputSchema": {"type": "object", "properties": {"trace_name": {"type": "string"}}, "required": ["trace_name"]},
    },
    {
        "name": "kb_get_gotchas",
        "description": f"{_KB_USAGE_PREAMBLE} Fetch known gotchas (optionally filtered by topic keyword).",
        "inputSchema": {"type": "object", "properties": {"topic": {"type": "string", "default": ""}}},
    },
    {
        "name": "kb_graph",
        "description": f"{_KB_USAGE_PREAMBLE} Load a specific graph (module-dependencies, service-call-graph, entity-relationships, or a cross-cut-flow).",
        "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]},
    },
    {
        "name": "kb_health",
        "description": "KB freshness + coverage snapshot. Safe to call any time. Call this first in a session to decide whether the KB is trustworthy.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "kb_feedback",
        "description": "Explicitly log a feedback signal: tool = which tool was useful/not, useful = bool, note = free-text.",
        "inputSchema": {"type": "object", "properties": {"tool": {"type": "string"}, "query": {"type": "string"}, "useful": {"type": "boolean"}, "note": {"type": "string", "default": ""}}, "required": ["tool", "query", "useful"]},
    },
]

TOOL_DISPATCH = {
    "kb_search": lambda a: kb_search(a["keyword"], a.get("limit", 10)),
    "kb_find_endpoint": lambda a: kb_find_endpoint(a["query"]),
    "kb_find_entity": lambda a: kb_find_entity(a["query"]),
    "kb_find_service": lambda a: kb_find_service(a["query"]),
    "kb_find_query": lambda a: kb_find_query(a["query"]),
    "kb_get_pattern": lambda a: kb_get_pattern(a["pattern_name"]),
    "kb_get_trace": lambda a: kb_get_trace(a["trace_name"]),
    "kb_get_gotchas": lambda a: kb_get_gotchas(a.get("topic", "")),
    "kb_graph": lambda a: kb_graph(a["name"]),
    "kb_health": lambda a: kb_health(),
    "kb_feedback": lambda a: kb_feedback(a["tool"], a["query"], a["useful"], a.get("note", "")),
}


# ─── Main loop (JSON-RPC stdio) ────────────────────────────────────────────────
def main() -> int:
    while True:
        msg = read_message()
        if msg is None:
            return 0
        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}

        if method == "initialize":
            send_result(req_id, {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "repo-mind-kb", "version": "1.0.0"},
            })
            continue

        if method == "tools/list":
            send_result(req_id, {"tools": TOOLS})
            continue

        if method == "tools/call":
            name = params.get("name", "")
            args = params.get("arguments") or {}
            fn = TOOL_DISPATCH.get(name)
            if not fn:
                send_error(req_id, -32601, f"Unknown tool: {name}")
                continue
            try:
                result = fn(args)
                send_result(req_id, {"content": [{"type": "text", "text": json.dumps(result, indent=2, default=str)}]})
            except Exception as e:
                send_error(req_id, -32603, f"Tool error in {name}: {e}")
            continue

        # Notifications (no id) — just consume.
        if req_id is None:
            continue
        send_error(req_id, -32601, f"Method not supported: {method}")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(0)
