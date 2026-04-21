# ai_showcase/lib/

JS dependencies for the showcase pages. **Not vendored in this repo** — the factory downloads them on first render (one-time, per engagement). Keeps the template repo slim.

## Required files

| File | Used by | Source |
|---|---|---|
| `vis-network.min.js` | `kb-explorer.html` | https://cdnjs.cloudflare.com/ajax/libs/vis-network/9.1.9/standalone/umd/vis-network.min.js |
| `marked.min.js` | (future) pattern/trace preview panels | https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js |

## How the factory fetches them

During `/build-llm-wiki` final render step (or on first `ai_showcase/build.sh` run):

```bash
mkdir -p ai_showcase/lib
curl -fsSL https://cdnjs.cloudflare.com/ajax/libs/vis-network/9.1.9/standalone/umd/vis-network.min.js -o ai_showcase/lib/vis-network.min.js
curl -fsSL https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js -o ai_showcase/lib/marked.min.js
```

Both are MIT-licensed and ~200KB total. Commit them to the engagement's git repo alongside the generated HTML — they're static assets the pages depend on.

## Why not a CDN link in the HTML?

The showcase is designed to work **offline** and **on GitHub Pages without egress**. A single `open ai_showcase/index.html` in a browser should render the full experience — no network round-trips. Local files are required for that.
