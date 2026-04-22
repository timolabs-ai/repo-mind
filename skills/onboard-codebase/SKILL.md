---
name: onboard-codebase
description: Set up a new codebase (any language) for archaeological documentation. Detects the tech stack, writes appropriate MCP config, language-specific Repomix ignore, creates wiki dir, detects engagement infra, prints pre-flight checklist. Factory entry point.
argument-hint: <source-repo-path> [--lang=java|node|python|go|rust|other]
allowed-tools: Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion
---

# onboard-codebase

You are setting up a **new codebase** for archaeological documentation via the `build-llm-wiki` Skill. The codebase may be in any language. This Skill detects the tech stack, writes the infrastructure files, creates the wiki destination, detects existing engagement state, and prints the pre-flight checklist — so the next step is just `/build-llm-wiki`.

**What this Skill does (7 automated steps):**
1. Resolve path + derive codebase name
2. **Detect tech stack** via multi-signal file markers (pom.xml, package.json, pyproject.toml, Cargo.toml, go.mod, etc.)
3. Write `.mcp.json` — always Repomix; JavaLens added only for Java
4. Write `.repomixignore` — language-specific template
5. Create the sibling wiki directory (`<parent>/<codebase>-wiki/` or `<parent>/<CODEBASE_UPPER>_WIKI/` for read-only source)
6. **Bootstrap engagement infra** (when none exists) — copy `engagement-template/` to the chosen location with tools, hooks, templates, stock .gitignore
7. Print pre-flight checklist noting detected stack, MCP decision, engagement infra status, and any caveats

**What this Skill does NOT do (judgment calls that stay human):**
1. Pick the first cluster — Survey substep's job
2. Override tech-stack detection if ambiguous — stops and asks
3. Ratify the outline — Confirm gate, always human
4. Decide whether to add a language-specific LSP MCP beyond Repomix — flagged to user
5. Decide ticket integration density — already decided as Q-009 (per-Recommendation refs only)

---

## Step 1 — Resolve the codebase path

Read `$ARGUMENTS`. If empty, ask: "Which codebase directory should I set up?"

```bash
ls <path>
```

Verify the directory exists and has source files. If it's empty, stop and ask.

Determine the **codebase name** from the directory name (e.g., `/path/to/billing-svc` → `billing-svc`).

Determine the **parent directory** (e.g., `/path/to/` — this is where the wiki dir + engagement infra live).

## Step 2 — Detect the tech stack

Run file-marker detection in parallel. The first strong match determines the primary language; report all matches so the user knows if it's polyglot.

```bash
cd <path>
ls pom.xml build.gradle build.gradle.kts settings.gradle 2>/dev/null         # Java
ls package.json tsconfig.json 2>/dev/null                                     # Node/JS/TS
ls pyproject.toml requirements.txt setup.py Pipfile 2>/dev/null              # Python
ls go.mod go.sum 2>/dev/null                                                 # Go
ls Cargo.toml 2>/dev/null                                                    # Rust
ls Gemfile 2>/dev/null                                                       # Ruby
ls composer.json 2>/dev/null                                                 # PHP
ls *.csproj *.sln 2>/dev/null                                                # .NET
```

Also sample the file extensions to confirm:

```bash
find <path> -maxdepth 4 -type f \( -name '*.java' -o -name '*.py' -o -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.jsx' -o -name '*.go' -o -name '*.rs' -o -name '*.rb' -o -name '*.php' -o -name '*.cs' \) 2>/dev/null | head -20
```

**Decision rules:**
- Single build-marker + consistent extensions → set primary language
- Multiple markers (e.g., package.json + pyproject.toml) → **polyglot**, ask user which is primary
- No markers but extensions found → set primary by majority extension count
- Nothing recognized → ask user, fall back to **universal**

If `--lang=X` was passed in arguments, use that and skip detection.

**Report to user:**
```
Detected tech stack: <primary>
Secondary signals: <list, if any>
Proceeding with: <primary> templates
```

## Step 3 — Language-specific runtime detection (only if Java)

Only for Java (the other stacks don't need runtime discovery for MCP config):

```bash
grep -E 'maven.compiler.source|maven.compiler.release|sourceCompatibility|java.version' <path>/pom.xml <path>/build.gradle* 2>/dev/null | head -5
```

Detect Java version → set `JAVA_HOME=/opt/homebrew/opt/openjdk@<version>`. Verify with `ls $JAVA_HOME/bin/java`. If missing: tell user to `brew install openjdk@<version>` and stop.

For non-Java stacks, skip this step.

## Step 4 — Write `.mcp.json`

**Always include Repomix.** Add structural tools ONLY where a validated MCP exists:

- **Java:** Use template `~/.claude/skills/onboard-codebase/templates/java-mcp.json` (Repomix + JavaLens). Substitute `{{JAVA_HOME}}` and `{{CODEBASE_PATH}}`.
- **Any other language:** Use template `~/.claude/skills/onboard-codebase/templates/universal-mcp.json` (Repomix only).

Write to `<codebase-path>/.mcp.json`.

**Why only Repomix for non-Java:** JavaLens is Java-specific (Eclipse JDT). For other languages, no equivalent has been validated in the factory yet. Repomix handles compression; Claude Code's built-in Grep/Glob/Read handle structural queries (less efficient than a dedicated LSP but effective). If a language-specific MCP is needed (e.g., for >1M LOC Python codebases where grep is slow), add it manually and capture the decision in a POSTMORTEM.

**Note: CodeGraphContext is NOT included by default.** Never used across 5 tranches.

## Step 5 — Write `.repomixignore`

Select the template based on detected language:
- `java` (maven) → `templates/repomixignore-maven`
- `java` (gradle) → `templates/repomixignore-gradle`
- `java` (mixed) → `templates/repomixignore-mixed`
- `node` → `templates/repomixignore-node`
- `python` → `templates/repomixignore-python`
- `go` → `templates/repomixignore-go`
- `rust` → `templates/repomixignore-rust`
- `other` or polyglot → `templates/repomixignore-universal`

Write the template to `<codebase-path>/.repomixignore`.

Then ask the user via AskUserQuestion:

> "Are there codebase-specific directories to exclude from Repomix packs? Common examples: `docs/`, `scripts/`, `sql/`, `data/`, `fixtures/`, `test-data/`. List any to add, or say 'none'."

Append any user-specified exclusions to `.repomixignore`.

## Step 6 — Create the wiki directory

```bash
mkdir -p <parent>/<codebase>-wiki/papers
```

## Step 7 — Engagement infra (detect or bootstrap)

There are two possible targets for engagement infra:
- **A. Alongside source:** `<parent>/` where source lives — for projects where the wiki is a sibling of source
- **B. Inside a separate wiki dir:** `<wiki-dir>/` created in Step 6 — for projects where source must remain read-only (wiki holds everything)

Check both locations for existing engagement markers (`tools/orchestrator.py`, `tickets/`, `memory/`):

```bash
ls <parent>/tools/orchestrator.py <parent>/tickets <parent>/memory 2>/dev/null
ls <wiki-dir>/tools/orchestrator.py <wiki-dir>/tickets <wiki-dir>/memory 2>/dev/null
```

**If engagement infra already exists at either location:** reuse it — this is a multi-codebase engagement. Note which path owns the tooling.

**If no engagement infra exists anywhere:** bootstrap by copying from `~/.claude/skills/onboard-codebase/engagement-template/`. Ask the user:

> "No engagement infra detected. I can bootstrap a fresh engagement (tickets/, memory/, tools/, git hooks) by copying the factory template. Where should it go?
> (A) At `<parent>/` — wiki and source as siblings, shared tooling
> (B) Inside `<wiki-dir>/` — tooling lives with the wiki, source stays completely untouched (recommended if source is read-only or has its own git repo)
> (C) Skip — codebase-only onboarding, no ticket tracking yet"

**On (A) or (B):** copy the engagement-template tree to the chosen location:

```bash
cp -R ~/.claude/skills/onboard-codebase/engagement-template/. <chosen-target>/
chmod +x <chosen-target>/tools/*.py
chmod +x <chosen-target>/.githooks/*
cp <chosen-target>/tools/linear.env.example <chosen-target>/tools/linear.env
```

**Seed `memory/domain-prime.md`** from the template. This gives Survey (in `/build-llm-wiki`) a real starting hypothesis instead of an empty slate, and also makes the first-session "Try right now" prompt land with real context.

```bash
# Copy the template and substitute placeholders with values gathered in Steps 2 + 9.
cp <chosen-target>/memory/domain-prime.md.template <chosen-target>/memory/domain-prime.md
# Then sed/awk (or a small Python snippet) to replace:
#   <DATE>              → today's ISO date
#   <CODEBASE_NAME>     → name from Step 1
#   <PRIMARY_STACK>     → primary from Step 2
#   <SECONDARY_SIGNALS> → secondary list from Step 2 (or "none")
#   <ENTRY_POINT_PATH>  → entry point from Step 9's detection rules
#   <TOP_DIRS>          → top-level dirs from Step 9
```

If the source repo has a README or ARCHITECTURE.md at root, read its first 40-60 lines and fill the "One-line purpose" / "Named domain entities" / "External systems" bullets. If no README exists, leave those as `"unknown — will infer from Survey."` — the template is designed to be refined, not to be complete at onboarding.

Tell the user explicitly:
- "Engagement infra copied to `<chosen-target>/`."
- "Tools (`orchestrator.py`, `linear_sync.py`, `ticket_parsers.py`) are path-parameterized via `__file__` — they work from their new home without edits."
- "Edit `<chosen-target>/tools/linear.env` with your Linear API key + team key before running any sync. The example file has placeholders. (Legacy: `tools/airtable.env` is still supported for Airtable-backed engagements.)"
- "Run `cd <chosen-target> && git init && git config user.name ... && git config user.email ... && git config core.hooksPath .githooks` to activate git + the hooks — or integrate with an existing parent repo at your discretion."
- "After linear.env is filled: `python3 <chosen-target>/tools/linear_sync.py init` creates the Linear team (if missing), workflow states, labels, and this engagement's Project."

**On (C):** skip. Record in the pre-flight that engagement infra was not created.

## Step 7b — Offer to install the PreToolUse KB-first hook

After (A) or (B), offer to install a Claude Code `PreToolUse` hook that fires before every Glob/Grep tool call. The hook emits a short reminder to stderr:

> *[repo-mind] Before using Glob/Grep: consult AGENTS.md + papers/ at `<wiki-path>` first. The KB likely has the answer. Cite file:LINE for claims.*

This is how the KB goes from opt-in (the agent may or may not read AGENTS.md) to default-on (the agent is nudged toward the KB on every exploration command). Inspired by Graphify's PreToolUse-hook pattern; addresses the "agent grep-walks past the KB" failure mode.

**Ask the user via AskUserQuestion:**

> "Install a PreToolUse hook in `~/.claude/settings.json` so Claude is reminded to consult this engagement's KB before every Glob/Grep?
> (A) Yes — install it globally. The reminder fires on any repo, not just this one. The reminder is just a stderr line; it doesn't block tool use.
> (B) Yes — install it scoped to this engagement only (writes to `<chosen-target>/.claude/settings.json` instead of global).
> (C) No — skip. I can install it later with `python3 tools/install_hook.py`."

**On (A) or (B):** read the template, substitute `{{WIKI_ROOT}}` with the engagement's wiki path, and **merge** (don't overwrite) into the target settings.json. Preserve any existing `hooks` keys the user already has. If `PreToolUse` already contains an entry for our hook (matched by the `[repo-mind]` marker in the command), skip silently.

```bash
# Pseudocode — the actual merge must be a JSON-aware merge, not a string replace.
TEMPLATE=~/.claude/skills/onboard-codebase/templates/claude-pretooluse-hook.json
TARGET=~/.claude/settings.json   # or <chosen-target>/.claude/settings.json for engagement-scope

python3 -c '
import json, sys, pathlib
template_path, target_path, wiki_root = sys.argv[1:4]
template = json.loads(pathlib.Path(template_path).read_text())
# Substitute {{WIKI_ROOT}} in every command string
def subst(obj):
    if isinstance(obj, dict): return {k: subst(v) for k, v in obj.items()}
    if isinstance(obj, list): return [subst(x) for x in obj]
    if isinstance(obj, str): return obj.replace("{{WIKI_ROOT}}", wiki_root)
    return obj
template = subst(template)
target = json.loads(pathlib.Path(target_path).read_text()) if pathlib.Path(target_path).exists() else {}
# Merge: preserve all existing hooks, append ours if not present
target.setdefault("hooks", {}).setdefault("PreToolUse", [])
marker = "[repo-mind]"
already_present = any(
    any(marker in h.get("command", "") for h in entry.get("hooks", []))
    for entry in target["hooks"]["PreToolUse"]
)
if not already_present:
    target["hooks"]["PreToolUse"].extend(template["hooks"]["PreToolUse"])
pathlib.Path(target_path).write_text(json.dumps(target, indent=2))
print(f"Hook merged into {target_path}")
' "$TEMPLATE" "$TARGET" "$WIKI_ROOT"
```

**On (C):** skip. Record in the pre-flight that the hook was not installed.

Tell the user explicitly:
- "The hook writes a reminder to stderr before every Glob/Grep tool call. It doesn't block anything."
- "To disable later: remove the `[repo-mind]`-tagged entry from the `PreToolUse` array in `<settings.json path>`."
- "To make the KB actively useful to the agent: run `python3 <wiki-path>/tools/exporter/exporter.py` after each tranche to regenerate AGENTS.md + CLAUDE.md + .cursor/rules."

## Step 8 — Security pre-flight scan (from T5 POSTMORTEM)

Grep the codebase for common hardcoded-secret patterns. Any hits become immediate-priority tickets:

```bash
grep -rn --include='*.java' --include='*.py' --include='*.js' --include='*.ts' --include='*.go' --include='*.rs' -E '(DEFAULT_ENCRYPTION_KEY|PRIVATE_KEY\s*=|AWS_SECRET|AWS_ACCESS_KEY|api_key\s*=\s*["\x27][A-Za-z0-9]{20,}|password\s*=\s*["\x27][^"\x27]{6,}|BEGIN (RSA |DSA |EC |PGP )?PRIVATE KEY)' <path> 2>/dev/null | head -20  # repo-mind:allowed-credential-literal
```

Report count and top 5 matches (with file:LINE). If any found: warn the user these are critical findings that should be confirmed in the first tranche.

## Step 9 — Print the "Your codebase's mind is installed" summary

Output a structured, action-oriented summary. The shape is: **what got installed → what I found → try something right now → next level if you want it.**

Collect the signals you'll need:
- `<codebase-name>`, `<primary>`, `<secondary signals>` — from Step 2
- `<file-count>` — quick count, e.g., `find <path> -type f | wc -l`
- `<top-dirs>` — 3-5 biggest directories by file count at depth 1
- `<entry-point>` — a single concrete file, picked by this priority order:
  1. For Python: `main.py`, `app.py`, `__main__.py`, or `src/main.py` if present
  2. For Node/TS: the `main` or `module` field in `package.json`, else `src/index.ts`/`src/index.js`
  3. For Java: the `@SpringBootApplication` class (grep one hit), else `Main.java`
  4. For Go: `main.go` at root, else `cmd/*/main.go`
  5. For Rust: `src/main.rs`
  6. Fallback: the file with the most inbound imports from a 1-minute grep — or just the biggest source file

Output:

```
═══════════════════════════════════════════════════════════════
  YOUR CODEBASE'S MIND IS INSTALLED — <codebase-name>
═══════════════════════════════════════════════════════════════

I mapped your repo for Claude. Here's what I found:

  Stack:          <primary> (+ <secondary signals, or "none">)
  Source files:   <file-count>
  Entry point:    <entry-point-path>
  Top-level dirs: <dir-1> <dir-2> <dir-3>

Security pre-flight: <N matches | clean>
  <top findings, if any>

─────────────────────────────────────────────────────────────
  Try right now. Paste this to Claude:
─────────────────────────────────────────────────────────────

  "Walk me through <entry-point-path>. Cite file:LINE for every
   claim. Consult the Repomix MCP before you grep."

From now on Claude consults the map I just installed (.mcp.json
+ PreToolUse hook if you enabled it) before grep-walking your
repo blind, and cites file:LINE-LINE for claims.

─────────────────────────────────────────────────────────────
  Next level (optional) — a full 8-section audit paper
─────────────────────────────────────────────────────────────

  cd <path> && claude
  /build-llm-wiki <parent>/<codebase>-wiki

  Produces: Karpathy-style paper, tiered findings
  (EXTRACTED / INFERRED / AMBIGUOUS), tickets, POSTMORTEM.
  ~90 min per tranche.

Files written:
  ✓ <path>/.mcp.json
  ✓ <path>/.repomixignore  (<lines> lines)
  ✓ <parent>/<codebase>-wiki/
  ✓ Engagement infra: <reused at X | created at X | skipped>

Notes for this stack:
  <language-specific caveats — e.g. "No JavaLens; Survey falls
   back to Repomix + Grep. Fine, just slower on structural queries.">
═══════════════════════════════════════════════════════════════
```

**Keep it punchy.** This is the user's first 2 minutes with the tool — they need to see *what happened* and *what to do next*, not a config dump. The file-written list sits at the bottom on purpose.

---

## Language-specific Survey caveats (for the pre-flight notes)

- **Java:** JavaLens handles class hierarchies, method resolution, subtype counts. Check 2 signal = subtype count or dependency count.
- **Python:** No LSP MCP. Use Grep for class/function definitions, `import` chains for dependencies. Check 2 signal = import count (grep `from X import` or `import X` hits).
- **Node/TS:** No LSP MCP. Use Grep for `export` / `import` patterns. Check 2 signal = import count across `.ts`/`.tsx`/`.js`.
- **Go:** No LSP MCP. Use Grep for `package X` + `import "X"`. Check 2 signal = package-level import count.
- **Rust:** No LSP MCP. Use Grep for `pub use` / `mod` hierarchies. Check 2 signal = `use` statement count.
- **Polyglot / other:** Rely entirely on Repomix packs + Grep. Check 2 signal = file count referencing the target.

---

## When to stop and ask

- Tech stack ambiguous (multiple build markers) → ask which is primary
- No engagement infra at parent dir → ask (A/B/C) per Step 7
- Security pre-flight finds a match → surface it to the user explicitly
- Build tool version unclear (Java specifically) → ask

---

*The codebase doesn't need to be Java. The factory works on any language, with the caveat that Java gets the richest structural tooling. For other languages, Repomix + Grep is the baseline — the Karpathy-style KB still compiles, just with different query shapes during Survey.*
