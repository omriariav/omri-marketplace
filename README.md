# Omri's AI Agent Marketplace

Personal marketplace of plugins, skills, commands, and utilities for Claude Code, Codex, Grok, and Cursor.

## Installation

Each CLI gets its own native manifest rather than relying on another vendor's compatibility layer:

| Runtime | Marketplace manifest | Per-plugin manifest |
|---------|----------------------|---------------------|
| Claude Code | `.claude-plugin/marketplace.json` | `.claude-plugin/plugin.json` |
| Codex | `.agents/plugins/marketplace.json` | `.codex-plugin/plugin.json` |
| Grok | `.grok-plugin/marketplace.json` | `.grok-plugin/plugin.json` |
| Cursor / `cursor-agent` | `.cursor-plugin/marketplace.json` | `.cursor-plugin/plugin.json` |

The examples below install or discover the `x` plugin; replace `x` with another plugin name from the marketplace.

### Claude Code

From the plugin UI:

```
/plugins → Marketplace → Add → omriariav/omri-marketplace
```

Or from a terminal:

```bash
claude plugin marketplace add omriariav/omri-marketplace
claude plugin install x@omri-marketplace
```

### Codex

```bash
codex plugin marketplace add omriariav/omri-marketplace
codex plugin list --marketplace omri-marketplace --available --json
codex plugin add x@omri-marketplace
```

### Grok

```bash
grok plugin marketplace add omriariav/omri-marketplace
grok plugin list --available --json
```

Then open `/marketplace` or `/plugins` in Grok to install the desired plugin.

### Cursor / `cursor-agent`

Cursor manages installation through **Customize** in the IDE, the interactive `/plugin` browser, or the team marketplace dashboard. The CLI can register and list marketplaces, but it does not yet expose a non-interactive `plugin install` command.

```bash
cursor-agent plugin marketplace add https://github.com/omriariav/omri-marketplace
cursor-agent plugin marketplace list --format json
```

For a team marketplace, import `https://github.com/omriariav/omri-marketplace` under **Dashboard → Plugins**. For local development, clone this repository and load the desired plugin directly:

```bash
cursor-agent --plugin-dir "$PWD/plugins/x"
```

## Runtime behavior

All marketplace entries have native manifests on all four runtimes. Component behavior differs only where the hosts expose different primitives:

| Plugin type | Claude Code | Codex | Grok | Cursor |
|-------------|-------------|-------|------|--------|
| Skill-based plugins | Native skills | Native skills | Native skills | Native skills |
| `copy` commands | Native commands + skills | Native skills | Native commands + skills | Native commands + skills |
| `coacher` frame | Session-start hook + skill | Manual skill | Session-start hook + skill | Always-on rule + skill |
| `natbag` snapshot | Hook + invocation fallback | Invocation fallback | Hook + invocation fallback | Invocation fallback |
| `model-picker` rules + launch checks | Session-start + PreToolUse hooks + skill | Manual skill | Manual skill | Manual skill |

`setup-pulse` and `claude-reviewer` can be invoked from every runtime, but their purpose remains configuring or reviewing Claude Code.

### Maintaining manifests

Claude marketplace metadata is the source of truth. Adding a plugin does not require hand-maintaining four catalogs:

1. Create `plugins/<name>/.claude-plugin/plugin.json` with a semantic version and add the plugin's components.
2. Add one entry to `.claude-plugin/marketplace.json`. `name` and local `source` are required; description, author, and keywords fall back to the plugin manifest when omitted.
3. Ensure the plugin has a Codex-compatible component: a skill, `.mcp.json`, or `.app.json`. For command-only plugins, the generator creates Codex skill wrappers automatically. Hook/rule/agent-only plugins need a hand-authored fallback skill because Codex does not ingest those Claude/Grok/Cursor primitives.
4. Regenerate and verify:

```bash
python3 scripts/sync-native-manifests.py
python3 scripts/sync-native-manifests.py --check
```

Display names, short descriptions, categories, and starter prompts are inferred for new plugins. Optional curated overrides live near the top of the generator; they are not required for onboarding.

Marketplace plugins are intentionally vendored in this repository: every source must be the local path `./plugins/<name>`. External or object-form Claude marketplace sources are not supported because Codex, Grok, and Cursor catalogs are generated from the vendored plugin files.

Pull requests run the same `--check` command, so a new or updated plugin cannot merge with stale native catalogs.

For a plugin with Claude/Grok hooks, the generator creates an empty Cursor hook override to prevent incompatible hook discovery. Replace it with a non-empty Cursor-native `.cursor-plugin/hooks.json` when needed; regeneration preserves that hand-authored translation.

### CI and releases

Every pull request to `main` runs the required `CI` check. It validates tracked JSON, Python, and shell files; exercises future-plugin generation and release fixtures; verifies generated marketplace catalogs; confirms that every native manifest has the same plugin name and semantic version; and runs real Codex, Grok, and Cursor CLI plugin smoke tests against pinned versions. A daily scheduled matrix repeats those smoke tests against each vendor's latest stable CLI so upstream compatibility breaks are detected without making pull requests depend on a moving target. Files ending in `.json` must contain strict JSON; use `.jsonc` for comment-bearing configuration where the consuming tool supports it.

Plugin releases are created from the source manifest, so adding a plugin does not require editing the release workflow:

1. Update `plugins/<name>/.claude-plugin/plugin.json` with the next semantic version.
2. Run `python3 scripts/sync-native-manifests.py` and commit all generated native manifests in the same pull request.
3. Merge the pull request after `CI` passes.
4. Open **Actions → Release plugin → Run workflow**, select `main`, and enter `<name>`.

The workflow re-runs validation, rejects duplicate releases, creates the canonical `<name>-v<version>` tag from `main`, and publishes a GitHub release with generated notes. New marketplace entries are discovered automatically by both CI and the release helper.

> **Migrating from `omri-cc-stuff`?** GitHub redirects the old repository URL, but Claude Code and Codex plugin IDs include the marketplace name and do not migrate automatically. Register `omri-marketplace`, reinstall the same plugins under their new `plugin@omri-marketplace` IDs, verify them, and only then remove the old marketplace. Plugin names are unchanged; versions continue independently as features are added.

## Commands

### `/copy:*` - Format & Copy to Clipboard

Copy data/tables/text to clipboard, formatted for your destination.

| Command | Description |
|---------|-------------|
| `/copy:slack` | Format for Slack (ASCII tables, `*bold*`) |
| `/copy:gchat` | Format for Google Chat (same as Slack) |
| `/copy:gmail` | Format for Gmail/email (rich text paste) |
| `/copy:gdocs` | Format for Google Docs (Markdown, paste via Edit → Paste from Markdown) |
| `/copy:jira` | Format for Jira Cloud (Markdown) |
| `/copy:md` | Markdown (standard syntax) |
| `/copy:cleartext` | Plain text (universal) |
| `/copy:richformat` | Rich Text Format (RTF) for Word, Pages |

**Usage:**
```
/copy:slack                    → Auto-detect what to copy, format for Slack
/copy:slack the summary table  → Copy specific content for Slack
/copy:gmail                    → Auto-detect, format as rich text for email
```

**Features:**
- Auto-detects what to copy from conversation context
- Formats text, tables, lists, code, summaries
- Numbers auto-formatted (e.g., `$2.45M` not `2450000`)
- QuickChart URLs for numeric data visualization

**Example:**
```
You: Compare the top programming languages

Claude: | Language   | Stars  | Growth |
        |------------|--------|--------|
        | Python     | 142K   | +18%   |
        | JavaScript | 128K   | +12%   |
        | Rust       | 89K    | +31%   |

You: /copy:slack

Claude: ✓ Copied to clipboard (format: Slack)
```

### `/gdoc-math` - Markdown + LaTeX → Google Doc with editable equations

Convert a Markdown file containing LaTeX math into a **native Google Doc whose equations are real, editable equation objects** — not images, not literal `$$` text. This is the gap `/copy:gdocs` can't fill: Google Docs' "Paste from Markdown" silently drops `$...$` math, and there's no Docs API to insert equations. The pipeline routes through `.docx` instead:

```
markdown+LaTeX  →[pandoc]→  .docx (OMML)  →[gws upload + convert]→  Google Doc
```

```
/gdoc-math ~/notes/laplace.md                 → convert a file
/gdoc-math ~/notes/laplace.md --name "Notes"  → set the Doc title
/gdoc-math                                    → use the last math content in the conversation
```

**Requirements** (the skill verifies all up front):
- [`pandoc`](https://pandoc.org) — `brew install pandoc`
- `python3` — parses `gws` output (default on macOS)
- [`gws`](https://github.com/omriariav/workspace-cli) (Google Workspace CLI), authenticated for Drive — `go install github.com/omriariav/workspace-cli/cmd/gws@latest` then `gws auth login`

**Features:**
- Inline (`$…$`) and display (`$$…$$`) math, plus `\(…\)` / `\[…\]` delimiters
- Equations land as native, clickable, editable Google Docs equation objects (verified via OMML round-trip)
- Auto-trashes the intermediate `.docx` — only the Google Doc remains
- Optional `default_folder_id` in `config.json` to drop Docs in a specific Drive folder
- Ships a runnable sample at `examples/math-demo.md`

> Use `/copy:gdocs` for plain prose/tables with no math (clipboard, instant). Use `/gdoc-math` when the content has formulas that must stay editable.

### `/x` - X (Twitter) from the command line, via xcli

> **Not an official X product.** This plugin and the `xcli` tool it uses are unofficial and independent: not affiliated with, endorsed by or supported by X Corp. "X" and "Twitter" are trademarks of X Corp. The plugin calls X's public API with your own developer credentials; you are responsible for following X's developer terms and for the API charges on your account.

Skills that are thin layers over [`xcli`](https://github.com/omriariav/xcli), a Go command-line client that covers the whole X API v2 (all 276 operations) plus curated everyday commands. The plugin holds no API logic: skills decide what to do and when to ask you, `xcli` does it.

| Command | What it does |
|---|---|
| `/x:read <url\|id> [--thread]` | Load a post (and the author's thread) into the conversation |
| `/x:post <text>` | Draft, preview with X's real character count, approve, post (single, thread, reply, quote, media), delete; learns your voice |
| `/x:bookmarks [--new]` | Latest bookmarks, or only what is new since the last check |
| `/x:timeline` | Home timeline, a user's posts, mentions, likes |
| `/x:search <query> [--archive]` | Recent or full-archive search |
| `/x:user <@handle>` | Profile lookup, `whoami` |
| `/x:engage` | Like, repost, bookmark, follow, mute, block, hide reply (and undo) |
| `/x:dm` | List and send direct messages |
| `/x:api` | Everything else: find an operation (`xcli ops`), read it (`xcli describe`), preview, run. Lists, spaces, communities, trends, usage, media, compliance, webhooks, streams, community notes, and more |
| `/x:setup` | Install `xcli`, store credentials, OAuth 2.0 login |

```
/x:post Announce the launch of our new attribution feature
/x:read https://x.com/jack/status/20 --thread
/x:bookmarks --new
/x:search "from:jack has:media" --limit 10
```

**Safety:** `xcli` refuses any request that changes data unless `--yes` is passed. The skills pre-approve only read and preview commands (`xcli preview <command>` shows exactly what a command would send and cannot send anything). For every write the skill shows you the preview and asks, and then Claude Code shows its own permission prompt for the real command (it may come from the hook below), which is the hard stop. The plugin also ships a Claude Code hook (`hooks/hooks.json`) that runs `xcli guard claude-code` before every Bash call, in any session where the plugin is enabled (outside the /x skills and in subagents too), even when your own settings allow `xcli`. It asks before an `xcli` command that sends with `--yes`, and before `xcli` commands that change local things without it (`--output FILE`, `auth setup|login|bearer|logout`, `spec update`); it stays silent for reads, `xcli preview` and commands that only mention xcli. It needs xcli v0.1.2 or newer and does nothing with an older or missing xcli. See it with `/hooks`. To turn it off, disable the plugin (which also removes the skills) or set `disableAllHooks: true`, which turns off every hook; Claude Code documents no way to disable a single plugin hook. Limits: it parses one command line and is best-effort, so it does not see an alias, function or variable defined in an earlier command, a script or Makefile target that runs xcli, or a renamed binary, and a deliberately obfuscated command can get past it; in dontAsk mode a write is denied rather than prompted. Verified on 2026-12-13: in a normal interactive Claude Code session the hook's "ask" shows a permission prompt with the guard's reason, also when an allow rule covers all of `xcli`, and in headless runs (`claude -p`) the ask becomes a refusal. Verified on 2026-12-13 with Claude Code 2.1.346: in a headless bypass-permissions run (the setting that skips permission prompts) the hook's "ask" still stopped the write (it became a refusal) while a read ran. An interactive bypass-permissions session was not tested, and this is observed behaviour of one version, not a documented guarantee, so still review commands yourself there. The control is your approval of the exact command (the skill's question, Claude Code's prompt, the hook's prompt); `xcli`'s refusal to write without `--yes` only guarantees that nothing is sent by accident.

**Setup (one-time):**
```bash
go install github.com/omriariav/xcli/cmd/xcli@latest   # needs xcli v0.1.2 or newer (v0.2.0 recommended: it adds the local post cache; the OAuth 2.0 login needs v0.1.5); check with `xcli version`
xcli auth setup                                          # OAuth 1.0a keys, native dialogs on macOS
xcli auth login --for bookmarks --client-id ID           # optional OAuth 2.0, granted in small pieces (see `xcli auth scopes`)
```
`xcli auth check <operation>` says whether an operation can run with your credentials and gives the one command that fixes it. Get keys from [developer.x.com](https://developer.x.com) -> your app -> Keys and Tokens. Alternatively set `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_TOKEN_SECRET`. Credentials saved by earlier versions of this plugin (Keychain service `x-api`) are picked up automatically. X bills reads per resource from a prepaid balance, so the skills keep limits small and check `xcli balance` (your remaining API credit) before large reads. Writes are billed too: measured on 2026-12-13 (approximate, the balance moves in whole cents), a post with a link cost about $0.20, while a plain post, each part of a 2-part thread and a post with a video cost about $0.01 each, and six engage writes (a like, a repost and a mute, each undone) plus one user lookup about $0.07 in total. The link is the expensive part, and the skills say so before a post or thread that carries links; before a thread or a batch of writes they state the likely total and report the balance afterwards.

### `/whts` - Read your own WhatsApp chats on macOS, via whts

> **Not affiliated with WhatsApp or Meta.** The plugin and the `whts` tool it uses are unofficial.

One skill on top of [`whts`](https://github.com/omriariav/whts-cli), a read-only command-line reader for the WhatsApp Desktop database on your Mac. It checks access, finds the chat, reads a bounded date range and says what it read.

```
/whts what did the book club decide about the next meeting?
```

- **Only you start it.** Claude Code and Codex are both set not to start it on their own. This was tested in Claude Code only.
- **What it may run:** it pre-approves `whts doctor`, `chats`, `messages` and `search`, and not `export-media`, which writes files.
- **Privacy:** what the agent reads goes to your AI provider, stays in the session transcript, and can be stored by plugins that record tool output, such as a memory plugin. Switch those off for sessions that read your chats.

**Requirements:** macOS, WhatsApp Desktop, Full Disk Access for your terminal app, and `go install github.com/omriariav/whts-cli/cmd/whts@latest`.

`plugins/whts` is a copy made from each [`whts-cli`](https://github.com/omriariav/whts-cli) release. Change it there, not here.

### `/skill-reviewer` - Skill Design Evaluation

Evaluate any skill's design quality against [best practices](https://x.com/trq212/status/2033949937936085378). Scores 10 dimensions (29-point rubric), detects anti-patterns, and optionally applies safe fixes.

```
/skill-reviewer publisher-lookup          → Review by skill name
/skill-reviewer --fix my-skill            → Review + auto-apply safe fixes
/skill-reviewer --compare skill-a skill-b → Side-by-side comparison
/skill-reviewer --with-logs my-skill      → Review + include transcript usage evidence
```

**Dimensions scored:** Progressive Disclosure, Description Quality, Gotchas, Non-Obvious Content, Flexibility, Setup & Config, Memory, Scripts, Frontmatter, Hooks Integration.

**Grades:** A (25-29), B (20-24), C (15-19), D (10-14), F (0-9)

**Skill cleanliness signals (v1.1.0):** Every per-skill review now includes a "Skill Cleanliness Signals" section adapting the [skill-cleaner methodology by @steipete](https://github.com/steipete/agent-scripts/blob/main/skills/skill-cleaner/SKILL.md) — description budget cost, duplicates across roots (with keep-priority), and opt-in usage evidence via `--with-logs`. Read-only; informs the rubric, doesn't replace it.

### `/find-session` - Search Past Conversations

Search past **Claude Code and Codex** session history by keyword and get the right resume command (`claude --resume <id>` or `codex resume <id>`) to pick up where you left off. Results from both sources interleave by recency, each tagged with its source.

```
/find-session deploy                → Search current project (both sources) for "deploy"
/find-session --all taboola         → Search across all projects
/find-session --all --codex taboola → Codex sessions only
/find-session --all --json auth     → Structured JSON output
```

**Features:**
- Two sources in one search: Claude Code (`~/.claude/projects/`) and Codex (`~/.codex/sessions/`)
- `--source claude|codex|both` (default `both`), with shorthand `--claude` / `--codex` / `--both`
- Searches user messages and custom titles (not assistant text); Codex previews skip injected `role: user` boilerplate (`# AGENTS.md`, `<environment_context>`, etc.)
- Word-boundary matching for clean terms, literal match for punctuation (`claude-mem`, `c++`)
- Shows custom title (from `/rename`) when set, falls back to first message preview (Codex has no titles → always preview-based)
- Codex subagent sessions (guardian judges, spawned children) excluded by default; `--include-subagents` to keep them
- Optional Haiku summarization for untitled sessions (asks before running)
- `--json` mode for programmatic use (adds `source` + per-result `resume_cmd`)
- Git-aware project root resolution (works from subdirectories); Codex sessions scoped by recorded `cwd`

**Configuration** (`config.json`):
| Setting | Default | Description |
|---------|---------|-------------|
| `max_results` | 20 | Max sessions to show |
| `use_haiku_summary` | true | Enable Haiku summarization prompt |
| `haiku_threshold` | 50 | Max results for Haiku to trigger |
| `haiku_model` | `claude-haiku-4-5-20251001` | Model for summarization |
| `exclude_slugs` | `[]` | Project slugs to skip in `--all` mode |

### `/claude-reviewer` - Claude Code Configuration Auditor

Review any project's `.claude/` folder setup against [best practices](https://x.com/akshay_pachaar/status/2035341800739877091). Scores 8 dimensions (24-point rubric), detects anti-patterns, and produces an actionable improvement report.

```
/claude-reviewer                       → Review current project
/claude-reviewer ~/Code/myproject      → Review specific project
/claude-reviewer --global              → Review only ~/.claude/ global config
/claude-reviewer --with-logs           → Add transcript-based unused-skill detection
```

**Skill fleet audit (v1.2.0):** Every report now includes a `## Skill Fleet Audit` section adapting the [skill-cleaner methodology by @steipete](https://github.com/steipete/agent-scripts/blob/main/skills/skill-cleaner/SKILL.md) at fleet level — total budget, trim candidates, duplicates across roots, and opt-in unused detection. Companion to `skill-reviewer v1.1.0`'s per-skill signals.

**Dimensions scored:** CLAUDE.md Quality, Permission Hygiene, Modular Instructions, Custom Commands, Skills Setup, Agent Configuration, Git Hygiene, Progressive Disclosure.

**Grades:** A (21-24), B (16-20), C (11-15), D (6-10), F (0-5)

### `/natbag` - Ben Gurion Airport (TLV) Flight Data

Live flight data, destination weather, and historical delay analysis for Ben Gurion Airport (TLV), pulling from [data.gov.il](https://data.gov.il/datasets/airport_authority/flydata) (flights) and [Open-Meteo](https://open-meteo.com/) (weather). A SessionStart hook quietly snapshots flight data so the historical database accumulates over time.

```
/natbag departures            → Departures board (status, gate, terminal)
/natbag arrivals              → Arrivals board
/natbag LY001                 → Status of a specific flight
/natbag delayed               → Only delayed / canceled flights
/natbag weather Paris         → Current weather at a destination city
/natbag history El Al         → On-time / delay history for an airline
```

**Features:**
- Bilingual (Hebrew + English) input and output
- Rolling ~3-day live window; gates, terminals, check-in zones
- Local SQLite history accrues daily snapshots → on-time performance, delay/cancellation rates, per-flight change tracking
- Ships IATA reference data (999 airlines, 9,240 airports); user history lives in `~/.natbag/`
- Pure Python 3 stdlib + `sqlite3` + `curl` — no API keys, no pip installs

### `coacher` - Peer-Collaborator Frame at Session Start

Primes Claude with a peer-collaborator stance at SessionStart (based on Amanda Askell's prompting philosophy — positive framing, permission to push back, no apology spirals). A SessionStart hook injects the frame from `frame.md`; edit that file to tune the stance.

| Command | Description |
|---------|-------------|
| `/coacher:status` | Integrity check — verify the frame is in the current context |
| `/coacher:audit` | Cross-check `frame.md` against your CLAUDE.md and flag stance conflicts |
| `/coacher:reset` | Re-anchor the frame mid-session if Claude drifts into hedging |
| `/coacher:rant <text>` | Vent raw frustration → Claude extracts the intent and acts on it |

Requires `python3` (stdlib only). The hook degrades gracefully — if python3 is missing or the frame is empty, it exits cleanly with no failure.

### `model-picker` - Right Model for Every Agent Launch

Applies Anthropic's [Which Claude model should you build with?](https://claude.dev/blog/which-claude-model-should-you-build-with/) guidance. A SessionStart hook injects the model/effort rules from `guide.md`; a PreToolUse hook checks every `Agent` (subagents and teammates) and `Workflow` launch for an explicit, task-appropriate `model`.

| Entry point | Description |
|-------------|-------------|
| `/model-picker:model-picker <task>` | Per-request recommendation: model, effort, why, optional split |
| `/model-picker:model-picker` | Load the rules manually (Codex, Grok, Cursor) |
| `model-picker:scout` agent | Haiku read-only scout for search, logs, and test output |

Set `MODEL_PICKER_MODE` in `settings.json` `env`: `advise` (default, note only), `enforce` (deny launches without a model), or `off`. Optionally delegate the choice to a decisions API (OpenAI, Google, TypeSafe Jev through a LiteLLM gateway, or any command) with `MODEL_PICKER_ROUTER`, and turn on a local-model tier with `MODEL_PICKER_LOCAL_HINT`. `MODEL_PICKER_STAMP=1` stamps each subagent result with the model that actually ran, and the bundled `ask_local` MCP tool runs tool-free text work on a local Ollama model. `/model-picker:report` shows launches, model mix, follow rate, spend by model, and the estimated saving from a local ledger (`MODEL_PICKER_VERBOSE=1` for live notes). See the [plugin README](plugins/model-picker/README.md). `MODEL_PICKER_INJECT=0` skips the session-start injection. Requires `python3`; hooks exit silently without it.

## Other Commands

| Command | Description |
|---------|-------------|
| `/setup-pulse` | Install [claude-pulse](https://github.com/omriariav/claude-pulse) statusline |

### `/setup-pulse` - Install Token Usage Statusline

Installs [claude-pulse](https://github.com/omriariav/claude-pulse) - shows real-time context usage in your statusline.

```
/setup-pulse
```

After running, you'll see: `72k/200k (36%)` with color-coded warnings (green/yellow/red).

## Contributing

Contributions welcome! Feel free to open a PR or issue.

## License

Free to use with attribution. Credit: [Omri Ariav](https://github.com/omriariav)
