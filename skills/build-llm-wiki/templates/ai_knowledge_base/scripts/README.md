# scripts/

Operational layer for the knowledge base. Stack-agnostic; heavy extraction logic is
delegated to per-stack hooks at `$PROJECT_ROOT/.repo-mind-stack-pack/`.

## Files

| Script | Purpose | Stack-specific? |
|---|---|---|
| `generate-registry.sh` | Emit 5 `registry/*.json` files | Delegates to `stack-pack/extract-registry.sh` |
| `generate-graphs.sh` | Emit `graphs/*.json` | Delegates to `stack-pack/extract-graphs.sh` |
| `lint-kb.sh` | Staleness + existence + reference checks | No |
| `validate-kb.sh` | Strict schema + structural + referential integrity | No |
| `kb-health-report.sh` | Human-readable coverage + freshness dashboard | No |
| `kb-mcp-server.py` | MCP stdio server — 11 query tools for Claude Code | No (reads the generic JSON shape) |
| `pre-commit-kb-check.sh` | Git hook: validate KB changes, flag source→KB drift | Drift-check delegates to stack-pack |
| `kb-feedback.py` | Append-only feedback log + summary | No |

## Stack-pack hook contract

The per-stack hooks live at `$PROJECT_ROOT/.repo-mind-stack-pack/` (fallback: `.kb-stack-pack/`). Three hooks expected:

```
.repo-mind-stack-pack/
├── extract-registry.sh    # emits 5 registry/*.json files
├── extract-graphs.sh      # emits graphs/*.json files
└── drift-check.sh         # returns non-zero if source changed but registry is stale
```

Environment each hook gets:

```bash
KB_DIR         # = <project>/ai_knowledge_base
REGISTRY_DIR   # = <project>/ai_knowledge_base/registry  (for extract-registry)
GRAPHS_DIR     # = <project>/ai_knowledge_base/graphs    (for extract-graphs)
PROJECT_ROOT   # = <project>
GIT_SHA        # = short SHA at time of run
NOW            # = UTC ISO timestamp
```

Stack-packs ship under `~/.claude/skills/onboard-codebase/stack-packs/<stack>/`. The `/onboard-codebase` skill symlinks the relevant stack-pack into the project root on detection.

## Install as a git pre-commit hook

The engagement template ships its own `.githooks/pre-commit` that handles parser validation + credential scans. If you want KB validation on pre-commit too:

```bash
cd <engagement-root>
cp ai_knowledge_base/scripts/pre-commit-kb-check.sh .githooks/pre-commit-kb
chmod +x .githooks/pre-commit-kb
# Then call it from your existing .githooks/pre-commit: add `./.githooks/pre-commit-kb || exit 1` near the end.
```

## Running the MCP server

Add to `.mcp.json` at project root:

```json
{
  "mcpServers": {
    "kb": {
      "command": "python3",
      "args": ["ai_knowledge_base/scripts/kb-mcp-server.py"]
    }
  }
}
```

Claude Code auto-starts the server when the project is opened.

## Why shell + Python stdlib, no dependencies

- Every engagement, regardless of stack, should be able to run these scripts on day one.
- Introducing a Python virtualenv, npm install, or Docker dependency into the KB's own tooling would defeat the purpose.
- The JSON-RPC framing in `kb-mcp-server.py` is hand-written so the MCP server works without the `mcp` pip package installed.
