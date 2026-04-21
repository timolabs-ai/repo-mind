"""repo-brain MCP Server — serves KB data on demand via Model Context Protocol."""

import json
import os
import sys
from datetime import date, datetime
from collections import Counter, defaultdict

# ─── Config ───

PROJECT_ROOT = os.environ.get("REPO_BRAIN_PROJECT", os.getcwd())
KB_DIR = os.path.join(PROJECT_ROOT, "ai_knowledge_base")
FEEDBACK_FILE = os.path.join(KB_DIR, "feedback.jsonl")

# Ensure KB directory exists for feedback logging
os.makedirs(KB_DIR, exist_ok=True)

# ─── Feedback auto-logging ───

def log_feedback(tool, query, found, result_count=0):
    try:
        event = {"timestamp": datetime.now().isoformat(), "tool": tool, "query": query,
                 "found": found, "result_count": result_count, "useful": None, "auto_logged": True}
        with open(FEEDBACK_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")
    except Exception as e:
        sys.stderr.write(f"repo-brain feedback log error: {e}\n")

# ─── MCP Protocol (stdio JSON-RPC 2.0, Content-Length framed) ───

def read_message():
    headers = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            sys.exit(0)
        line = line.decode("utf-8").strip()
        if line == "":
            break
        if ":" in line:
            k, v = line.split(":", 1)
            headers[k.strip().lower()] = v.strip()
    length = int(headers.get("content-length", 0))
    if length == 0:
        return {}
    return json.loads(sys.stdin.buffer.read(length).decode("utf-8"))

def send_message(msg):
    body = json.dumps(msg).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(body)}\r\n\r\n".encode("utf-8"))
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()

def send_result(id, result):
    send_message({"jsonrpc": "2.0", "id": id, "result": result})

def send_error(id, code, message):
    send_message({"jsonrpc": "2.0", "id": id, "error": {"code": code, "message": message}})

# ─── KB Data Loading (lazy, cached) ───

_cache = {}

def load_json(rel_path):
    if rel_path not in _cache:
        full = os.path.join(KB_DIR, rel_path)
        if os.path.exists(full):
            with open(full) as f:
                _cache[rel_path] = json.load(f)
        else:
            _cache[rel_path] = {}
    return _cache[rel_path]

def load_md(rel_path):
    full = os.path.join(KB_DIR, rel_path)
    if os.path.exists(full):
        with open(full) as f:
            return f.read()
    return f"File not found: {rel_path}"

# ─── Tool Implementations ───

def kb_search(keyword, limit=10):
    kw = keyword.lower()
    results = {"endpoints": [], "models": [], "services": [], "queries": []}

    # Endpoints — handles both Spring (controllers[].endpoints[]) and FastAPI (handlers[] with path)
    for fname in ("registry/endpoints.json",):
        data = load_json(fname)
        for mod_name, mod in data.get("modules", {}).items():
            for ctrl in mod.get("controllers", mod.get("handlers", [])):
                name = ctrl.get("class", ctrl.get("name", ""))
                base = ctrl.get("base_path", ctrl.get("path", ""))
                # Match on handler name or path
                if kw in name.lower() or kw in base.lower():
                    results["endpoints"].append({"name": name, "file": ctrl.get("file", ""), "path": base, "module": mod_name})
                else:
                    # Check nested endpoints (Spring style)
                    for ep in ctrl.get("endpoints", []):
                        if kw in ep.get("function", "").lower() or kw in ep.get("path", "").lower():
                            results["endpoints"].append({"name": name, "file": ctrl.get("file", ""), "method": ep["method"], "path": base + ep.get("path", ""), "function": ep["function"]})
                            break

    # Models/entities
    for fname in ("registry/models.json", "registry/entities.json"):
        data = load_json(fname)
        for ent in data.get("entities", data.get("models", [])):
            name = ent.get("class", ent.get("name", ""))
            if kw in name.lower() or kw in ent.get("table", "").lower():
                results["models"].append({"name": name, "table": ent.get("table", ""), "file": ent.get("file", "")})

    # Services
    data = load_json("registry/services.json")
    for svc in data.get("services", []):
        if kw in svc.get("class", svc.get("name", "")).lower() or kw in svc.get("module", "").lower():
            results["services"].append({"name": svc.get("class", svc.get("name", "")), "file": svc.get("file", ""), "module": svc.get("module", "")})

    # Queries
    data = load_json("registry/queries.json")
    for mod_name, mod in data.get("modules", {}).items():
        for feature, features in mod.items():
            if isinstance(features, dict):
                for fk, fd in features.items():
                    if isinstance(fd, dict):
                        for q in fd.get("queries", []):
                            if kw in q.lower():
                                results["queries"].append({"name": q, "file": fd.get("file", ""), "module": mod_name})

    for key in results:
        results[key] = results[key][:limit]
    total = sum(len(v) for v in results.values())
    results["_summary"] = f"Found {total} results for '{keyword}'"
    return results

def kb_find_endpoint(query):
    q = query.lower()
    data = load_json("registry/endpoints.json")
    matches = []
    for mod_name, mod in data.get("modules", {}).items():
        for ctrl in mod.get("controllers", mod.get("handlers", [])):
            name = ctrl.get("class", ctrl.get("name", ""))
            base = ctrl.get("base_path", "")
            if q in name.lower() or q in base.lower():
                matches.append({"name": name, "file": ctrl.get("file", ""), "base_path": base, "tag": ctrl.get("tag"), "module": mod_name, "endpoints": ctrl.get("endpoints", [])})
                continue
            matched = [ep for ep in ctrl.get("endpoints", []) if q in (base + ep.get("path", "")).lower() or q in ep.get("function", "").lower()]
            if matched:
                matches.append({"name": name, "file": ctrl.get("file", ""), "base_path": base, "module": mod_name, "matched_endpoints": matched})
    return {"matches": matches[:15], "total": len(matches)}

def kb_find_model(query):
    q = query.lower()
    matches = []
    for fname in ("registry/models.json", "registry/entities.json"):
        data = load_json(fname)
        for ent in data.get("entities", data.get("models", [])):
            name = ent.get("class", ent.get("name", ""))
            score = 0
            if q == name.lower(): score = 100
            elif q in name.lower(): score = 80
            elif q == ent.get("table", "").lower(): score = 90
            elif q in ent.get("table", "").lower(): score = 70
            elif q in " ".join(ent.get("id_fields", [])).lower(): score = 50
            if score > 0:
                rels = []
                for rname in ("graphs/model-rels.json", "graphs/entity-relationships.json"):
                    rel_data = load_json(rname)
                    for r in rel_data.get("relationships", rel_data.get("edges", [])):
                        if name in (r.get("from", ""), r.get("to", "")):
                            rels.append(r)
                matches.append({**ent, "relationships": rels[:10], "_score": score})
    matches.sort(key=lambda x: -x.pop("_score", 0))
    return {"matches": matches[:10], "total": len(matches)}

def kb_find_service(query):
    q = query.lower()
    data = load_json("registry/services.json")
    matches = []
    for svc in data.get("services", []):
        name = svc.get("class", svc.get("name", ""))
        if q in name.lower() or q in svc.get("module", "").lower():
            callers = []
            for gname in ("graphs/service-deps.json", "graphs/service-call-graph.json"):
                graph = load_json(gname)
                for node in graph.get("services", graph.get("nodes", [])):
                    iface = svc.get("interface", name)
                    if iface in node.get("dependencies", []) or name in node.get("dependencies", []):
                        callers.append(node.get("class", node.get("name", "")))
            matches.append({**svc, "called_by": callers[:10]})
    return {"matches": matches[:10], "total": len(matches)}

def kb_find_query(query):
    q = query.lower()
    data = load_json("registry/queries.json")
    matches = []
    for mod_name, mod in data.get("modules", {}).items():
        for feature, features in mod.items():
            if isinstance(features, dict):
                for fk, fd in features.items():
                    if isinstance(fd, dict):
                        for qn in fd.get("queries", []):
                            if q in qn.lower() or q in mod_name.lower() or q in feature.lower():
                                matches.append({"name": qn, "file": fd.get("file", ""), "module": mod_name, "feature": feature})
    return {"matches": matches[:20], "total": len(matches)}

def kb_get_pattern(pattern_name):
    name = pattern_name.lower().replace(" ", "-").replace("_", "-")
    if not name.endswith("-pattern"):
        name += "-pattern"
    return {"pattern": name, "content": load_md(f"patterns/{name}.md")}

def kb_get_trace(trace_name):
    name = trace_name.lower().replace(" ", "-").replace("_", "-")
    traces_dir = os.path.join(KB_DIR, "traces")
    if os.path.exists(traces_dir):
        for f in os.listdir(traces_dir):
            if f.endswith(".md") and name in f.lower().replace(".md", ""):
                return {"trace": f.replace(".md", ""), "content": load_md(f"traces/{f}")}
    available = [f.replace(".md", "") for f in os.listdir(traces_dir) if f.endswith(".md") and f not in ("TEMPLATE.md", "TRACE-TEMPLATE.md")] if os.path.exists(traces_dir) else []
    return {"error": f"Trace '{trace_name}' not found", "available": available}

def kb_get_gotchas(topic=""):
    content = load_md("annotations/gotchas.md")
    if not topic:
        return {"content": content}
    tl = topic.lower()
    sections = content.split("\n## ")
    matched = ["## " + s for s in sections if tl in s.lower()]
    rules = load_md("annotations/business-rules.md")
    for s in rules.split("\n## "):
        if tl in s.lower():
            matched.append("## " + s)
    return {"topic": topic, "content": "\n\n".join(matched) if matched else content}

def kb_health():
    result = {"registry": {}, "staleness": {}}
    reg_dir = os.path.join(KB_DIR, "registry")
    if os.path.exists(reg_dir):
        for f in os.listdir(reg_dir):
            if not f.endswith(".json"): continue
            data = load_json(f"registry/{f}")
            meta = data.get("_meta", {})
            result["registry"][f] = {k: v for k, v in meta.items() if k.startswith("total_")}
            gen = meta.get("generated", "")
            if gen:
                try:
                    days = (date.today() - date.fromisoformat(gen)).days
                    status = "fresh" if days <= 7 else "aging" if days <= 14 else "stale" if days <= 30 else "expired"
                    result["staleness"][f] = {"days_old": days, "status": status}
                except (ValueError, TypeError):
                    result["staleness"][f] = {"status": "unknown"}
    return result

def kb_feedback_tool(tool, query, useful, note=""):
    event = {"timestamp": datetime.now().isoformat(), "tool": tool, "query": query,
             "found": True, "useful": useful, "note": note, "auto_logged": False}
    os.makedirs(os.path.dirname(FEEDBACK_FILE), exist_ok=True)
    with open(FEEDBACK_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")
    return {"status": "recorded", "message": f"Feedback: {'useful' if useful else 'not useful'} for {tool}({query})"}

def kb_feedback_report():
    events = []
    if os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE) as f:
            for line in f:
                line = line.strip()
                if line:
                    try: events.append(json.loads(line))
                    except json.JSONDecodeError: continue
    if not events:
        return {"message": "No feedback data yet."}
    total = len(events)
    found_count = sum(1 for e in events if e.get("found"))
    explicit = [e for e in events if e.get("useful") is not None]
    useful_count = sum(1 for e in events if e.get("useful") is True)
    miss_events = [e for e in events if e.get("found") is False]
    gap_queries = Counter(e["query"] for e in miss_events if e.get("query"))
    tool_usage = Counter(e["tool"] for e in events)
    tool_stats = {}
    for t, count in tool_usage.most_common():
        te = [e for e in explicit if e.get("tool") == t]
        tu = sum(1 for e in te if e.get("useful"))
        tool_stats[t] = {"queries": count, "feedback": len(te), "useful": tu,
                         "effectiveness": f"{(tu/len(te)*100):.0f}%" if te else "n/a"}
    return {"summary": {"total": total, "hit_rate": f"{(found_count/total*100):.0f}%",
                        "misses": len(miss_events), "useful": useful_count},
            "top_gaps": [{"query": q, "count": c} for q, c in gap_queries.most_common(10)],
            "by_tool": tool_stats}

# ─── MCP Tool Definitions ───

TOOLS = [
    {"name": "kb_search", "description": "Search across all KB registries by keyword.",
     "inputSchema": {"type": "object", "properties": {"keyword": {"type": "string"}, "limit": {"type": "integer", "default": 10}}, "required": ["keyword"]}},
    {"name": "kb_find_endpoint", "description": "Find API endpoints by URL path, handler name, or method.",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "kb_find_model", "description": "Find data models/entities by class, table, or field name.",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "kb_find_service", "description": "Find a service by name. Returns deps, methods, and callers.",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "kb_find_query", "description": "Find named queries by name or module.",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "kb_get_pattern", "description": "Get a canonical code pattern (e.g., controller, service, model).",
     "inputSchema": {"type": "object", "properties": {"pattern_name": {"type": "string"}}, "required": ["pattern_name"]}},
    {"name": "kb_get_trace", "description": "Get an end-to-end flow trace for a feature.",
     "inputSchema": {"type": "object", "properties": {"trace_name": {"type": "string"}}, "required": ["trace_name"]}},
    {"name": "kb_get_gotchas", "description": "Get known gotchas and pitfalls, optionally filtered by topic.",
     "inputSchema": {"type": "object", "properties": {"topic": {"type": "string", "default": ""}}}},
    {"name": "kb_health", "description": "Check KB freshness and registry stats.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "kb_feedback", "description": "Report whether a KB result was useful. Call after using any kb_ tool.",
     "inputSchema": {"type": "object", "properties": {"tool": {"type": "string"}, "query": {"type": "string"}, "useful": {"type": "boolean"}, "note": {"type": "string", "default": ""}}, "required": ["tool", "query", "useful"]}},
    {"name": "kb_feedback_report", "description": "Get KB effectiveness report — hit rate, gaps, staleness.",
     "inputSchema": {"type": "object", "properties": {}}},
]

HANDLERS = {
    "kb_search": lambda a: kb_search(a["keyword"], a.get("limit", 10)),
    "kb_find_endpoint": lambda a: kb_find_endpoint(a["query"]),
    "kb_find_model": lambda a: kb_find_model(a["query"]),
    "kb_find_service": lambda a: kb_find_service(a["query"]),
    "kb_find_query": lambda a: kb_find_query(a["query"]),
    "kb_get_pattern": lambda a: kb_get_pattern(a["pattern_name"]),
    "kb_get_trace": lambda a: kb_get_trace(a["trace_name"]),
    "kb_get_gotchas": lambda a: kb_get_gotchas(a.get("topic", "")),
    "kb_health": lambda a: kb_health(),
    "kb_feedback": lambda a: kb_feedback_tool(a["tool"], a["query"], a["useful"], a.get("note", "")),
    "kb_feedback_report": lambda a: kb_feedback_report(),
}

# ─── Main Loop ───

def main():
    while True:
        try:
            msg = read_message()
            if not msg:
                continue
            method = msg.get("method", "")
            id = msg.get("id")
            params = msg.get("params", {})

            if method == "initialize":
                send_result(id, {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                                 "serverInfo": {"name": "repo-brain-kb", "version": "1.0.0"}})
            elif method == "notifications/initialized":
                pass
            elif method == "tools/list":
                send_result(id, {"tools": TOOLS})
            elif method == "tools/call":
                name = params.get("name", "")
                args = params.get("arguments", {})
                handler = HANDLERS.get(name)
                if handler:
                    try:
                        result = handler(args)
                        query_str = args.get("keyword", args.get("query", args.get("pattern_name", args.get("trace_name", args.get("topic", "")))))
                        rc = len(result.get("matches", [])) if isinstance(result, dict) and "matches" in result else (1 if result.get("content") else 0)
                        log_feedback(name, query_str or "", rc > 0 or bool(result.get("content")), rc)
                        send_result(id, {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]})
                    except Exception as e:
                        log_feedback(name, str(args), False, 0)
                        send_result(id, {"content": [{"type": "text", "text": json.dumps({"error": str(e)})}], "isError": True})
                else:
                    send_error(id, -32601, f"Unknown tool: {name}")
            elif method == "ping":
                send_result(id, {})
            elif id is not None:
                send_error(id, -32601, f"Method not found: {method}")
        except json.JSONDecodeError:
            continue
        except Exception as e:
            sys.stderr.write(f"repo-brain MCP error: {e}\n")
            sys.stderr.flush()

if __name__ == "__main__":
    main()
