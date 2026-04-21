# ai_showcase/

Polished static HTML viewer over the engagement's knowledge base. Shipped as templates by `build-llm-wiki`; the factory fills in per-engagement data and writes the result into `<wiki>/ai_showcase/`.

## Pages (7)

| File | Purpose | Audience |
|---|---|---|
| `index.html` | Card-grid home linking to the other 6 pages | Everyone |
| `kb-explorer.html` | Interactive graph (vis.js) of `service-call-graph` + `entity-relationships` + searchable registries | Developers exploring the KB |
| `docs-vs-kb.html` | Side-by-side: what docs contain vs. what the KB contains; when to use which | New teammates, tech leads |
| `how-to-use-kb.html` | Four workflows for using the KB with Claude Code (MCP, direct, slash commands, CLAUDE.md) | Developers in day-to-day flow |
| `integrations.html` | How the engagement wires into Linear / Airtable / GitHub / Slack + how to add a new tool | Ops / platform team |
| `how-we-built-this.html` | The engagement playbook — 7-step tranche cycle, POSTMORTEMs, compounding | Tech leads, newcomers |
| `developer-session.html` | 30-minute onboarding walkthrough for devs + leads | Onboarding sessions |
| `kb-data.js` | Generated bundle: the KB's JSON collapsed into one JS file the HTML pages load | (consumed by `kb-explorer.html`) |

## Templating tokens

The HTML templates use double-curly-brace tokens that the factory replaces at render time:

```
{{ENGAGEMENT_NAME}}         — human-readable engagement name
{{CODEBASE_NAME}}           — repo name (e.g. "keycloak")
{{PINNED_SHA}}              — short git SHA
{{N_ENDPOINTS}}             — total endpoints in registry/endpoints.json
{{N_ENTITIES}}              — total entities in registry/entities.json
{{N_SERVICES}}              — total services in registry/services.json
{{N_QUERIES}}               — total queries in registry/queries.json
{{N_PATTERNS}}              — count of patterns/*.md
{{N_TRACES}}                — count of traces/*.md
{{N_DOC_FILES}}             — count of ai_documentation/*.md
{{REPO_MIND_URL}}           — https://github.com/timolabs-ai/repo-mind
{{SHOWCASE_LAST_BUILT}}     — ISO timestamp of last render
```

## Dependencies

The pages expect two JS libraries in `lib/`:

- `vis-network.min.js` — network graph rendering
- `marked.min.js` — markdown-to-HTML in the browser for pattern/trace preview

Download them once per engagement (not committed; fetched on factory run):

```bash
curl -fsSL https://cdnjs.cloudflare.com/ajax/libs/vis-network/9.1.9/standalone/umd/vis-network.min.js -o lib/vis-network.min.js
curl -fsSL https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js -o lib/marked.min.js
```

## How `kb-data.js` is built

Run (from the engagement root):

```bash
python3 -c "
import json, os, glob
kb = {}
for f in glob.glob('ai_knowledge_base/registry/*.json') + glob.glob('ai_knowledge_base/graphs/*.json'):
    kb[os.path.basename(f)[:-5]] = json.load(open(f))
kb['_built'] = '$(date -u +%FT%TZ)'
with open('ai_showcase/kb-data.js', 'w') as o:
    o.write('window.KB_DATA = ' + json.dumps(kb) + ';')
"
```

The HTML pages then just `<script src="kb-data.js"></script>` and read `window.KB_DATA.endpoints`, `window.KB_DATA.service-call-graph`, etc. No server needed — everything static.

## Local preview

```bash
cd <wiki>/ai_showcase/
python3 -m http.server 8000
# Open http://127.0.0.1:8000/
```

## Publishing

GitHub Pages is the intended target. Either:

- **Sibling repo:** push `ai_showcase/` contents to `<org>/<codebase>-showcase`, enable Pages.
- **Same repo, /docs:** move `ai_showcase/` → `docs/` and enable Pages from `/docs`.
- **Behind a link share:** zip and send. It's 7 HTML + 2 JS libs + 1 data bundle; no server.
