# model-picker

Applies Anthropic's [Which Claude model should you build with?](https://claude.dev/blog/which-claude-model-should-you-build-with/) guidance (Nov 2026) to every session and every agent launch. Optionally hands the choice to a decisions API and adds a local-model tier.

## Install

```bash
claude plugin marketplace add omriariav/omri-marketplace
claude plugin install model-picker@omri-marketplace
```

## What it does

| Component | Behavior |
|-----------|----------|
| SessionStart hook | Injects the `<model-picker-guide>` rules from `guide.md` (model by task, effort before model, fan-out limits). |
| PreToolUse hook on `Agent`/`Task` | Checks subagent and teammate launches. A missing `model` gets a recommendation (tier + effort); a model two or more tiers off the task gets a note. Skips `fork`, built-ins that pick their own model, and agents whose definition pins `model`. |
| PreToolUse hook on `Workflow` | Flags `agent()` calls in workflow scripts that set no `model`. |
| `/model-picker:model-picker [task]` | Per-request recommendation (model, effort, why, source, optional split). No argument loads the rules (Codex/Cursor/Grok fallback). |
| `hooks/model_picker.py route "<task>"` | CLI: prints the recommendation as JSON. |
| `model-picker:scout` agent | Haiku read-only scout for search, logs, and test output. |
| SubagentStop hook | Records each finished subagent's tokens, model, cost, and the cost at the session model. |
| PostToolUse hook on `Agent` | With `MODEL_PICKER_STAMP=1`, stamps each subagent result with the model that actually ran, its effort, tokens, cost, and whether it followed the recommendation. |
| `ask_local` MCP tool | Runs tool-free text work on a local Ollama model at $0, stamped and logged. |
| `/model-picker:report [period]` | Launches, model mix, follow rate, router stats, spend by model, estimated saving; also opens an HTML version. |

## Settings

Set as environment variables (for example in `settings.json` → `env`), or as the same keys in a JSON file at `~/.config/model-picker/config.json` (override the path with `MODEL_PICKER_CONFIG`). Environment wins over the file. Keep company-specific gateway settings in that file, outside any repo.

| Variable | Values | Default |
|----------|--------|---------|
| `MODEL_PICKER_MODE` | `advise`: note only, launch proceeds. `enforce`: deny launches without a model, with the recommendation in the reason. `off`. | `advise` |
| `MODEL_PICKER_INJECT` | `0` skips the SessionStart injection. | `1` |
| `MODEL_PICKER_LOCAL_HINT` | Turns on the `local` tier. Text telling Claude how to reach the local model. | unset |
| `MODEL_PICKER_ROUTER` | `heuristic`, `openai-decisions`, `google-decisions`, `command` | `heuristic` |
| `MODEL_PICKER_ROUTER_PRICE` | Your router's price in US dollars per 1,000 requests. Use `0` for a free router. The report applies this rate to the whole period. | unset |
| `MODEL_PICKER_ROUTER_URL` | Base URL. Point `openai-decisions` at any LiteLLM gateway that serves `/v1/decisions`. | vendor URL |
| `MODEL_PICKER_ROUTER_MODEL` | Decision model | `gpt-6-luna` / `gemini-decision-1` |
| `MODEL_PICKER_ROUTER_API_KEY_ENV` | Name of the env var that holds the key; `none` sends no auth header (gateways on a private network) | `OPENAI_API_KEY` / `GEMINI_API_KEY` |
| `MODEL_PICKER_ROUTER_API_KEY_CMD` | Command that prints the key (e.g. `security find-generic-password -w -s my-gateway`) | unset |
| `MODEL_PICKER_ROUTER_HEADERS` | JSON object of extra headers (attribution, redaction) | `{}` |
| `MODEL_PICKER_ROUTER_METADATA` | JSON object sent as request `metadata` (`openai-decisions`) | `{}` |
| `MODEL_PICKER_ROUTER_CMD` | Executable for `command`: JSON `{task, tiers, efforts}` on stdin, JSON `{tier, effort, confidence}` on stdout. On a non-zero exit, the last line it wrote to stderr is logged as `router_error` in the ledger (never shown to Claude), so write the reason there | unset |
| `MODEL_PICKER_ROUTER_INPUT` | What task text leaves the machine: `description` (agent's short description), `summary` (+ the prompt's opening `Task: … Stakes: …` line, which guide rule 8 asks Claude to write without names, paths or data; common emails, URLs, file paths and long tokens are scrubbed and it is capped at 300 characters, but names are not detected; nothing extra when the prompt has no such line), `brief` (+ first 500 prompt chars), `full` (+ up to 8000). Descriptions are sent as written, names included | `description` |
| `MODEL_PICKER_ROUTER_QUESTIONS` | `shadow` (`openai-decisions` only): also ask the router ten yes/no questions about the task (simple? read-only? a review? needs expert judgment? large? leads other agents? render-and-check? a costly mistake? checked by tests? a synthesis someone acts on?), map the answers to a model and effort with plain rules (`routers.tier_from_answers`), and log that pick as `shadow` next to the normal one, fitted to your tiers and floors. Nothing you or Claude see changes. It doubles decisions-API calls; they run in parallel and a slow one adds at most 0.5 s. Launches that set a model are only routed with `MODEL_PICKER_ROUTER_ON_EXPLICIT=1`. Best with `MODEL_PICKER_ROUTER_INPUT=summary` | off |
| `MODEL_PICKER_ROUTER_TIMEOUT` | Seconds | `3` |
| `MODEL_PICKER_ASK` | `0` stops noticing a model or effort you name in your prompt (see [You asked for it](#you-asked-for-it)) | `1` |
| `MODEL_PICKER_ROUTER_PROFILES` | Named router setups to switch between with `/model-picker:router` (see Router profiles). Config file only: an environment variable is ignored | unset |
| `MODEL_PICKER_ROUTER_PAUSE` | Minutes to skip router calls after 3 failures in a row (calls that ran in parallel and failed together, such as launches sent in one message, count once; timeouts, connection or HTTP errors, a router/key command exiting non-zero) or one rejected request (HTTP 400/401/403/404/405/407). Connection failures and rejections pause every call (launches use the keyword heuristic, the prompt line skips the call); repeated prompt or launch failures pause only that kind of call (see the decisions API section). One line tells you when a pause starts. Otherwise a launch whose router call fails, has no key, or is skipped by a pause shows `model-picker: gpt-6-luna unavailable (timed out); keyword rules used`, and so does a prompt the prompt line would have routed, without the last part (with `1`, once per break). A prompt answer also clears the launch count after a connection error; launch timeouts keep counting. Shared by all sessions (`router-health.json` in the state dir; delete it to retry at once). `0` never pauses | `10` |
| `MODEL_PICKER_ROUTER_MIN_CONFIDENCE` | Below this, the heuristic decides | `0.5` |
| `MODEL_PICKER_ROUTER_ON_EXPLICIT` | `1` also asks the router about launches that already set a model, so every launch gets a real verdict (follow rate and credited savings depend on it). Costs one router call (~0.7 s) per launch | `0` |
| `MODEL_PICKER_LOG` | `0` turns off the local ledger | `1` |
| `MODEL_PICKER_STATE_DIR` | Where the ledger lives | `~/.config/model-picker` |
| `MODEL_PICKER_VERBOSE` | `1` shows a one-line note per launch and per finished subagent | `0` |
| `MODEL_PICKER_PRICES` | JSON price overrides per tier, $ per million tokens | built-in list prices |
| `MODEL_PICKER_STAMP` | `1` stamps subagent results with the model and effort that actually ran, and whether that followed the recommendation (a launch that sets a model is judged by the router only with `MODEL_PICKER_ROUTER_ON_EXPLICIT=1`; otherwise by the keyword rules, which name a model but no effort) | `0` |
| `MODEL_PICKER_STAMP_REPLIES` | `1` asks Claude to end every reply with its model id | `0` |
| `MODEL_PICKER_OLLAMA_MODEL` | Ollama model for `ask_local`; also turns on the `local` tier | unset |
| `MODEL_PICKER_OLLAMA_URL` | Ollama base URL | `http://localhost:11434` |
| `MODEL_PICKER_OLLAMA_TIMEOUT` | Seconds per `ask_local` call | `120` |
| `MODEL_PICKER_OLLAMA_RAW` | Per-model raw prompt for `ask_local` (see below): `{"<model>": {"template": "...{prompt}...", "stop": [...]}}` | unset |
| `MODEL_PICKER_OLLAMA` | `0` hides the `ask_local` tools | `1` |
| `MODEL_PICKER_TIERS` | Tiers this environment can launch, e.g. `haiku,sonnet,opus` where Fable isn't enabled. Others are never recommended or offered to the router. A missing tier is replaced by the next stronger available one; only when nothing stronger exists (e.g. no Fable) does work step down, at high effort. A value naming no Claude tier is ignored with a warning | all |
| `MODEL_PICKER_SEATS` | External seats beside the Claude tiers, shadow only (see [External seats](#external-seats-shadow-mode)): a JSON array or comma-separated list of `local:<model>` and `cli:<name>:<model>` | unset |
| `MODEL_PICKER_CARDS` | Model-card file for the seats (JSON) | `cards.json` next to the config file |
| `MODEL_PICKER_ROUTING` | Static routing file: task kind to seat (JSON) | `routing.json` next to the config file |
| `MODEL_PICKER_SEATS_SAMPLE` | Shadow 1 in N of the launches that set no model: `1` every one, `0` shadow off. A value that isn't a whole number of 0 or more is ignored with a warning | `5` |
| `MODEL_PICKER_FLOORS` | JSON `{"pattern": "tier"}` or `{"pattern": "tier/effort"}`: your own minimum model (and effort) per kind of task, e.g. `{"review": "opus/high"}`. A stronger model meets it at any effort; an unavailable floor model is replaced by the nearest available one. A launch below it is reminded of the rule; an omitted effort counts as below an effort floor. Matched against the launch description and agent type (first 300 characters); a plain word matches at a word start, anything else is a regex and runs as written. Never lowers a recommendation. A launch on the floored tier counts as followed, and its saving is listed under your rule, not credited to model-picker | unset |
| `MODEL_PICKER_BUDGET_FILE` | Path to a local JSON file with today's spend and a soft daily cap (see [Daily spend cap](#daily-spend-cap)). Unset: no spend signal | unset |
| `MODEL_PICKER_BUDGET_ENFORCE` | `0`: shadow, record what the spend levels would change and change nothing. `1`: step recommendations down near the cap | `0` |
| `MODEL_PICKER_BUDGET_MAX_AGE` | Minutes: a spend file older than this gives no signal (a value that is not a positive number means the default) | `15` |
| `MODEL_PICKER_ROUTER_BUDGET` | `1`, together with `MODEL_PICKER_BUDGET_ENFORCE=1`: at 80%+ of the cap a `command` router gets today's spend (a line at the end of the task text, and `budget` on stdin) and may weigh it. HTTP decisions APIs never get it | `0` |
| `MODEL_PICKER_PROMPT_ROUTE` | Shows the decisions API's raw pick for a prompt (`model-picker: gpt-6-luna → sonnet/high (0.96, 521 ms)`). You see it, Claude doesn't. `1`: only at natural breaks, where switching the session model is cheap: a session's first prompt, the first after `/compact` or a resume, and the first after `MODEL_PICKER_PROMPT_ROUTE_IDLE` minutes without a prompt. Other prompts aren't sent. A break stays open until the router replies, so after a short reply, a slash command or a router failure it carries over to the next eligible prompt; if the router can't be used, one `gpt-6-luna unavailable (…)` line says so per break, not on every prompt. If the state dir isn't writable, every prompt is routed. `always`: every prompt. Needs a router; only the prompt's first 200 characters are sent, whatever `MODEL_PICKER_ROUTER_INPUT` says. Skips slash commands, agent notifications and replies under three words | `0` |
| `MODEL_PICKER_PROMPT_ROUTE_IDLE` | Minutes without a prompt (agent notifications and slash commands count as prompts) after which the next one counts as a natural break (the prompt cache has gone cold). `0` turns the idle break off | `60` |

API keys are read from the environment or `API_KEY_CMD`, never from the config file.

## Daily spend cap

model-picker can weigh today's AI spend against a soft daily cap. It does not compute spend: another tool writes a small JSON file, and `MODEL_PICKER_BUDGET_FILE` points to it. model-picker only reads it, and takes the cap from the file.

```json
{"v": 1, "day": "2026-12-18", "tz": "UTC", "usd": 72.4, "cap": 100.0, "over": false, "updated": "2026-12-18T13:24:19Z"}
```

A missing or unreadable file, another schema, a `day` that is not today in the file's `tz`, or an `updated` older than `MODEL_PICKER_BUDGET_MAX_AGE` minutes gives no signal: nothing changes.

The step is deterministic and runs in code after the decisions API (or the heuristic) picks; the router never decides it.

| Spend | Step |
|---|---|
| 50% of the cap | a note in the reason |
| 80% | effort one level down (never below `low`) |
| 95%, and over the cap | also one model down: Fable to Opus, Opus to Sonnet; never down to Haiku, and never two levels at once (when the next model down is not available, only effort steps) |

Your `MODEL_PICKER_FLOORS` rules run again on the stepped pick, so they always win; the reason then says "budget wanted X, your rule kept Y". A model or effort you name in the prompt (see [You asked for it](#you-asked-for-it)) is a minimum in the same way: "use opus" keeps Opus, but "use haiku" does not stop a step from Opus to Sonnet. Asks are noticed only while `MODEL_PICKER_ASK` and `MODEL_PICKER_LOG` are on; with either off, only floors can keep a pick. An explicit launch above the spend-aware pick (at 95% or more, with enforcement on) gets one line of advice; nothing is ever denied for spend.

A `command` router can weigh the spend instead. With `MODEL_PICKER_ROUTER_BUDGET=1` and `MODEL_PICKER_BUDGET_ENFORCE=1`, at 80% of the cap or more, the task text it gets for an agent launch ends with a line like "Today's AI spend: 83% of the daily soft cap ($83 of $100). Prefer a cheaper model or lower effort where the task allows it.", and its stdin gets `"budget": {"level": "near", "pct": 0.83, "usd": 83.0, "cap": 100.0}`. A router that weighed it answers `"budget_applied": true`: model-picker keeps its pick (floors and asks still apply) and does not step it again, and the report counts it as "already weighed by the router". Without the flag, model-picker's own step runs on the answer. In shadow mode the router gets nothing, because its own downgrade would be live. HTTP decisions APIs and the prompt-route line (`MODEL_PICKER_PROMPT_ROUTE`) never get the spend.

**Shadow first.** With `MODEL_PICKER_BUDGET_ENFORCE=0` (the default) recommendations do not change. Each launch's ledger entry records the spend level and what the step would have done, and `/model-picker:report` sums it up, in the text report and in the HTML page's Details:

```markdown
- Spend cap: 7 launch(es) checked at 80%+ of the daily cap; 3 would step down in shadow mode (opus/medium -> sonnet/low ×2, opus/high -> opus/medium ×1); 1 kept by your rule or a model you asked for.
```

The prompt line warns on every prompt while spend is over the cap, and once per session (per day) when spend first reaches 80% and 95%, in shadow mode too.

## Decisions APIs

A decisions API answers typed questions (here: which tier, which effort) with calibrated probabilities and no generated text, in roughly 100 ms. The router asks two choice questions, takes the answer when confidence clears the threshold, and otherwise falls back to the keyword heuristic. Router errors never block a launch; the recommendation's `source` says what decided. When the keyword heuristic stands in for a router that failed, was paused or was unsure, it never tells Claude to move a launch to a weaker model: it is too rough to argue a launch down. A router that keeps failing (say, a gateway behind a VPN that is off) is paused for `MODEL_PICKER_ROUTER_PAUSE` minutes, so prompts and launches stop waiting on it; 3 failed prompts in a row pause just the prompt line (prompts get only 3 s), and 3 failed launches in a row pause just launches (parallel launches that fail together count once); connection failures and rejections from either also count toward pausing everything. After a pause, calls try again; an answer clears the count for its own kind of call and the shared one. A prompt answer also clears the launch count when the last launch failure was a connection error; a timeout keeps counting, because a short prompt that answers says nothing about long launch inputs.

| Provider | Router | Notes |
|----------|--------|-------|
| [OpenAI Decisions](https://developers.openai.com/api/docs/guides/decisions) | `openai-decisions` | `POST /v1/decisions`, model `gpt-6-luna` |
| [Google Decisions](https://aistudio.google.com/docs/decisions-api) | `google-decisions` | `POST /v1beta/decisions`, model `gemini-decision-1` |
| [TypeSafe Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev) | `openai-decisions` via a LiteLLM gateway that serves Jev on `/v1/decisions`, or `command` | Early access |
| Anything else | `command` | Wrap any provider or private gateway in a script |

**Privacy:** with a router configured, task text goes to that service. The default `description` input sends only the agent's short description. Use `brief` or `full` only with a provider you trust with your code, and add your gateway's redaction header through `MODEL_PICKER_ROUTER_HEADERS`.

Example (LiteLLM gateway, in `~/.config/model-picker/config.json`):

```json
{
  "MODEL_PICKER_ROUTER": "openai-decisions",
  "MODEL_PICKER_ROUTER_URL": "https://llm-gateway.example.com",
  "MODEL_PICKER_ROUTER_MODEL": "typesafe/jev-latest",
  "MODEL_PICKER_ROUTER_API_KEY_ENV": "LITELLM_API_KEY",
  "MODEL_PICKER_ROUTER_HEADERS": {"x-litellm-enable-message-redaction": "true"},
  "MODEL_PICKER_ROUTER_METADATA": {"tags": ["service:model-picker"]}
}
```

### Router profiles

Keep several router setups in the config and switch with one command: `/model-picker:router` lists them and marks the current one, and `/model-picker:router <name>` switches (from a shell: `python3 hooks/model_picker.py router [name]`). A profile's `settings` are written into the config file (`null` removes a key) and everything else is kept; the previous file is saved as `config.json.prev` next to it (next to the link's target when the config is a symlink). Optional `on_leave` and `on_select` shell commands run when you switch away from or to a profile, for example to stop or start a local model server. Their output is discarded, so a server started in the background returns at once; a command still running after 60 s is stopped. A failing command is reported by its exit code only (run it by hand to see why), and the switch stays. Put every setting that differs between profiles in each profile, so a switch never carries one over (here, the hosted API sees only the description, while the local router also reads the summary line). `keywords` is built in: no router, keyword rules only. Hooks read the config on every call, so a switch needs no restart; a `MODEL_PICKER_*` environment variable still overrides the file, and the command says so.

```json
"MODEL_PICKER_ROUTER_PROFILES": {
  "hosted": {
    "description": "hosted decisions API, task description only",
    "settings": {"MODEL_PICKER_ROUTER": "openai-decisions", "MODEL_PICKER_ROUTER_MODEL": "gpt-6-luna",
                 "MODEL_PICKER_ROUTER_INPUT": "description", "MODEL_PICKER_ROUTER_CMD": null,
                 "MODEL_PICKER_ROUTER_TIMEOUT": null}
  },
  "local": {
    "description": "local model through the command router",
    "settings": {"MODEL_PICKER_ROUTER": "command", "MODEL_PICKER_ROUTER_CMD": "~/routers/local_router.py",
                 "MODEL_PICKER_ROUTER_INPUT": "summary", "MODEL_PICKER_ROUTER_TIMEOUT": "6"},
    "on_select": "~/routers/start-server.sh",
    "on_leave": "~/routers/stop-server.sh"
  }
}
```

## External seats (shadow mode)

A **seat** is a model outside Claude that you could hand work to: `local:<model>` (a model on your machine, run by a local agent CLI) or `cli:<name>:<model>` (another vendor's command-line agent). Seats are in **shadow mode**: model-picker records what it would pick and changes nothing. Recommendations stay Claude tiers, in the same words, and model-picker never runs a seat. There is no setting to make seat picks live.

1. List your seats in `~/.config/model-picker/config.json`:

   ```json
   {"MODEL_PICKER_SEATS": ["local:example-model", "cli:example-cli:example-model"]}
   ```

2. Describe them in your own card file, `~/.config/model-picker/cards.json` (or wherever `MODEL_PICKER_CARDS` points). Start from [`examples/cards.example.json`](examples/cards.example.json) and replace the placeholders. Keep the file outside any repo: it says what your organization allows.
3. Optionally, write your own static routing in `~/.config/model-picker/routing.json` (or `MODEL_PICKER_ROUTING`), starting from [`examples/routing.example.json`](examples/routing.example.json).
4. Check the setup: `python3 hooks/model_picker.py seats` lists each seat as the router reads it, the routes, and every warning.

**Cards.** `{"cards": [...]}`, one card per choice:

| Field | Value | Required |
|---|---|---|
| `name` | The seat (`local:…`, `cli:…:…`) or a Claude tier (`haiku`, `sonnet`, `opus`, `fable`) | yes |
| `kind` | `seat` or `tier` | yes |
| `can` | What it can do | yes |
| `cannot` | What it can't do | no |
| `company_data` | `true` / `false`: may it receive company data | seats |
| `cost_per_mtok` | `{"input": $, "output": $}` per million tokens; zeros for a free local model | no |
| `latency` | A short note | no |

The router reads each card as the description of that choice (text fields are cut at 500 characters). A tier card replaces the built-in description of that tier in the seat pick only; the live recommendation never reads cards. A seat without a usable card is not offered to the router.

**Routing file.** `{"task kind": "seat or tier"}`. A task kind is matched like a `MODEL_PICKER_FLOORS` pattern (a plain word at a word start, anything else as a regex) against the launch description and agent type; the first match in file order wins.

**Which launches.** Only a launch that sets **no** `model` is eligible: one that names a model is never shadowed. Skipped and pinned agent types and `agent()` calls inside workflows aren't either. A launch denied in `enforce` mode for setting no model is eligible (its retry names one). The session rules ask Claude to set a model on every launch, so eligible launches can be few.

**Sampling.** Of the eligible launches, 1 in 5 is shadowed by default (`MODEL_PICKER_SEATS_SAMPLE`: `1` every one, `0` none). The pick is a hash of the session and tool-use ids, so the same launch always gets the same answer.

**What is logged.** One `seat_shadow` line per shadowed launch goes to the ledger (`log.jsonl` in the state dir), with the recommendation that was actually made (`rec_tier`, `rec_effort`, `rec_source`), the sampling rate (`sample`), the routing file's pick (`static`) and the router's pick (`router`):

```json
{"ts": 1800000000.0, "kind": "seat_shadow", "session": "…", "tool_use_id": "…", "agent_type": "general-purpose", "description": "Summarize the notes", "outcome": "missing", "rec_tier": "haiku", "rec_effort": "medium", "rec_source": "heuristic", "sample": 5, "static": {"pick": "local:example-model", "rule": "summarize", "company_data": true}, "router": {"pick": "haiku", "confidence": 0.9, "source": "openai-decisions:gpt-6-luna", "ms": 140}, "router_called": true, "seats": ["local:example-model"]}
```

Problems with your files never stop or change a launch: they show up as `warnings` on the line, and in `model_picker.py seats`. With `MODEL_PICKER_LOG=0` nothing is shadowed.

**Cost and privacy.** Without a router (`MODEL_PICKER_ROUTER`), `router` says `skipped` and only the static pick is recorded. With a usable seat card and an active router, each sampled launch makes **one more router call**, even for Explore, scout and Plan. The seat call and any API key command it needs (`MODEL_PICKER_ROUTER_API_KEY_CMD`) run in a separate background process, so the launch doesn't wait for them.

Failed seat calls never start a router pause. Each sampled launch keeps making a call that counts toward router calls and estimated cost, even if the reply fails or times out. Seat calls do respect a pause started by live routing.

The seat call sends the same task text as the live pick (`MODEL_PICKER_ROUTER_INPUT`) plus your seat names and card text, so put nothing in a card that the router's provider shouldn't see. The routing file stays on your machine.

A `command` router gets `{"mode": "seats", "task", "tiers", "efforts", "choices": {name: description}}` on stdin and answers `{"choice": "<name>", "confidence": 0.9}`. Check `mode` first: a command that only knows tiers gets this call too, and its answer is logged as an error.

## Visibility and savings

Every checked launch and every finished subagent is appended to a local ledger, `~/.config/model-picker/log.jsonl` (mode 600, rotated at 5 MB). Nothing leaves the machine.

- **Decisions** (PreToolUse): time, session, agent type, the short description (never the prompt), the model chosen (or the session model it inherited), the recommended tier and effort, what decided it (decisions API or heuristic) with confidence and latency, and whether the launch followed the recommendation. Skipped and pinned launches are logged too.
- **Usage** (SubagentStop): the subagent's tokens (input, output, cache reads, 5-minute and 1-hour cache writes), deduplicated per API message, read from its transcript. It is joined to the launch through the transcript's `toolUseId`.
- **Cost and saving**: each subagent is priced at its actual model and again at the session model, which it would have inherited without an explicit `model`. A local model (no Claude tier in its id) counts as $0; a Claude model with no known price claims no saving.
- **Attribution**: a recommendation that is only the "opus when unsure" fallback never judges an explicit model (listed as unjudged). Otherwise, only subagents whose explicit model matched model-picker's recommendation, and whose agent definition did not already set that model, are credited to model-picker. Agents pinned by their own definition (like `model-picker:scout`), explicit models that ignored the recommendation, inherited models, and launches with no record are listed separately and not credited.

Rotated files are kept as `log.<epoch>.jsonl` (newest 10); writes are serialized with a file lock, so parallel subagents never interleave or lose lines. A subagent resumed and stopped again is counted once (its latest, cumulative usage); a launch denied in `enforce` mode and retried counts once.

**Router cost.** Set `MODEL_PICKER_ROUTER_PRICE` in the environment or config file to the number of dollars you pay per 1,000 calls. The report subtracts the estimated cost of recorded requests from the saving credited to model-picker. With a missing or invalid price, it shows the count and how to set the price, leaving cost and net saving unknown. Changing the price affects reports only.

Each launch request counts, even if the hook denies the launch. Each routed prompt and manual `route` request counts too. Shadow mode sends all the yes/no questions together in one additional request. A seat pick (see [External seats](#external-seats-shadow-mode)) is one additional request too. A router command counts once when it starts. Failed replies and timeouts after dispatch can still incur charges, so the estimate includes them. Confirmed connection failures, key lookups, paused or skipped requests, keyword picks and `ask_local` calls add nothing. The launch reply rate covers only primary requests for launches that went ahead.

Older logs can confirm some calls but missed others, including failed prompt requests. For mixed logs the report shows when complete counting begins. The new accounting adds flags to existing records and stores only a timestamp and event type for failed prompts and manual requests.

`/model-picker:report 7d` (or `today`, `24h`, `30d`, `all`; `--json` for raw numbers) prints the summary below and opens the same numbers as an HTML page (`~/.config/model-picker/report.html`: one self-contained, owner-only file with no network requests, in light or dark mode):

```markdown
**model-picker report (7d)**

**Saved by model-picker: $3.94**. 13 agent(s) followed its recommendation. At this pace, about $17 a month.
- Total difference vs the session model: $5.20 (77% of $6.73), including your rules, agent definitions and own picks; the breakdown below the table says who gets credit.
- Router calls: 17 · Set MODEL_PICKER_ROUTER_PRICE in dollars per 1,000 calls to estimate router cost.
- Costs for jobs redone on a stronger model are not deducted, so actual savings may be lower.

- Launches: 23 (19 checked, 4 skipped as fork/pinned/built-in)
- Explicit model: 17/19 (89%)
- Followed recommendation: 14/17 (82%)
- Launch models: haiku 11, sonnet 5, opus 3
- Usable router replies for launches: 16/17 (p50 720 ms, avg confidence 0.9)

| Model | Agents | Input | Output | Cache read | Cost | At session model | Saved |
|---|---:|---:|---:|---:|---:|---:|---:|
| sonnet | 5 | 410.2K | 38.1K | 2.10M | $1.43 | $2.86 | $1.43 |
| haiku | 11 | 320.5K | 61.0K | 3.40M | $0.10 | $3.87 | $3.77 |

- Subagent spend: $1.53; at the session model it would have been $6.73. Total difference: $5.20 (77%).
- Credited to model-picker: $3.94 (13 agent(s) that followed its recommendation).
  - Not credited, model set by the agent's own definition (would have happened anyway): 3 agent(s), $1.26
```

(Illustrative numbers.) The report opens with the saving credited to model-picker; for `7d` it adds a monthly figure at that pace (the week times 30/7, left out under $1; one day is too noisy to extrapolate). If following model-picker cost more than the session model would have (it recommended stronger models), the first line says "Extra cost of model-picker's picks" instead. Prices are Claude API list prices per million tokens: Haiku 5.5 $0.10 input / $0.50 output for prompts up to 100K tokens ($0.50 / $2.50 above), Sonnet 5.5 $2 / $10, Opus 5.5 $4 / $20, Fable 5.2 $8 / $40, with cache reads at $0.01 (Haiku), $0.10, $0.20, $0.20. Cache writes use the standard 1.25x (5-minute) and 2x (1-hour) input multipliers. The saving is an estimate: same tokens, different price. A larger model may finish in fewer tokens, so treat the saving as an upper bound.

The report does not deduct the cost of jobs redone on a stronger model because it cannot reliably distinguish a redo from a follow-up. On a 10-cent job, a 2-cent attempt followed by a 10-cent redo still shows 8 cents saved. You spent 12 cents, 2 cents more than using the stronger model once.

With `MODEL_PICKER_VERBOSE=1` you also see each decision as it happens:

```
model-picker: model-picker:scout on haiku → recommends haiku/medium (jev-latest 0.97, 640 ms)
model-picker: model-picker:scout on claude-haiku-5-5 used 247,607 tokens, ~$0.009 vs ~$0.337 on opus
```

## Model stamps

Asking a model which model it is gives unreliable answers, and behind a gateway it is simply wrong. With `MODEL_PICKER_STAMP=1`, the model name comes from the transcript instead: the API response records exactly which model answered.

- **Foreground subagents:** when the `Agent` call returns, a line like this is shown to you and added to Claude's context, and Claude is told to name that model when it reports the result:
  `[model-picker] general-purpose ran on claude-haiku-5-5 at low effort · 13K tokens · ~$0.001 (~$0.055 on opus) · ✓ followed gpt-6-luna (haiku/low)`
- **Background subagents:** their `Agent` call returns at launch, so the stamp is queued when they finish (SubagentStop) and delivered on the session's next turn (UserPromptSubmit), which also fires when the agent's result notification arrives. Claude sees it next to the agent's report and names the model; you see it too. Queued stamps sit in `pending-stamps.jsonl` (24 h) and are delivered exactly once to their own session; a resumed agent's newer stamp is delivered again. Stamps don't carry over after `/clear`.
- **`ask_local` answers** end with `[model-picker] answered by ollama:<model> · N in / M out tokens · $0 · Xs`.
- **Replies (opt-in):** `MODEL_PICKER_STAMP_REPLIES=1` asks Claude to end every reply with its model id, taken from its system prompt. Off by default because it adds a line to every reply.

## Local models

### Bundled Ollama tool (`ask_local`)

The plugin ships a small stdlib MCP server (`mcp/local_server.py`) with two tools: `ask_local(prompt, system?, max_tokens?, model?)` and `list_local_models()`. Set `MODEL_PICKER_OLLAMA_MODEL` (for example `qwen2.5:7b-instruct`) and:

- the `local` tier turns on: the session rules tell Claude to consider calling `ask_local` directly, instead of launching an agent, for tool-free text work on text it already has (summarize, classify, extract, translate, rephrase), and `/model-picker:model-picker` can recommend it. Agent launches themselves are never recommended `local` (the agent is already being launched with tools), so the launch hook can't misroute tool work to a model that has none;
- each call is logged to the ledger (model, token counts, seconds; never the prompt or answer) and shows up in `/model-picker:report` with what it would have cost at Haiku prices.

Without a configured model the tools still list but return a clear error naming the installed models; with Ollama stopped they return "not reachable" instead of failing. `MODEL_PICKER_OLLAMA=0` hides them. Small local models are fine for simple transformation and weak at reasoning or long structured writing, so check what they return.

#### Raw prompt for one model (`MODEL_PICKER_OLLAMA_RAW`)

Some models need their own turn format, and Ollama's chat template gets it wrong. For a model with an entry in `MODEL_PICKER_OLLAMA_RAW` (in the environment as JSON, or in `~/.config/model-picker/config.json` as an object), `ask_local` calls `/api/generate` with `raw: true`, the filled template as the prompt, and your `stop` list. Models without an entry still use `/api/chat`. Example for Muse Glimmer:

```json
{"MODEL_PICKER_OLLAMA_RAW": {"muse-glimmer-1.5:30b": {"template": "<|begin_of_text|><|start|>user<|message|>{prompt}<|eot|><|start|>assistant to=user<|message|>", "stop": ["<|eot|>", "<|eom|>"]}}}
```

This format is unofficial: Ollama PR #18687 shows the `to=user` channel, but Meta has not documented it. `{prompt}` is required. If the caller passes `system`: with a `{system}` placeholder it is filled in there (write the system turn in the same channel format around it; with no system the placeholder becomes empty), otherwise the system text is put before the prompt. If the raw call fails, returns nothing, or the answer contains a channel marker (`<|start|>` or `to=self`), `ask_local` retries once through `/api/chat` and the stamp says `raw fallback`. A bad setting is ignored with a warning on stderr.

### Other routes

Claude Code sends every request to one Anthropic-format endpoint, so beyond `ask_local` a local model is reached either through a gateway that routes by model name (set `ANTHROPIC_BASE_URL` to the gateway and `ANTHROPIC_DEFAULT_HAIKU_MODEL` to the local model's name, so `model: haiku` runs locally) or through an MCP tool that wraps the local server. Set `MODEL_PICKER_LOCAL_HINT` to describe whichever you use. The session rules and `/model-picker:model-picker` then offer `local` for pure text work on text already in hand (summarize, classify, extract, translate); agent launches and workflow steps are never routed to it, since a local model has no tools.

Tests: `python3 plugins/model-picker/tests/test_model_picker.py`. Requires `python3` 3.9 or newer (stdlib only); hooks exit silently without it.

## You asked for it

When your prompt names a model or effort (`run the search on haiku`, `use opus at high effort`, `spawn a sonnet agent`), Claude reads it and the guide tells it your ask beats the recommendation. model-picker uses its own reading of your prompt to label launches, track recommendations and decide when to give advice. It never overrides the model you explicitly launch.

- A launch on the model you asked for gets no advice, and its stamp ends `· your call (opus/high effort); gpt-6-luna said sonnet/medium`.
- The report lists those launches as your picks: they leave the follow rate, and their savings are listed under you, not credited to model-picker.
- When the router's prompt line is shown (`MODEL_PICKER_PROMPT_ROUTE`), it ends `· you asked for opus`. With `1` that line appears only at natural breaks; launches are labeled either way.
- Launches on anything else are judged as usual. An ask that names only an effort is shown on the prompt line but doesn't mark launches.

Detection looks for a request such as `use opus`, `spawn a sonnet agent` or `Can you run the search on haiku?`. Nested Markdown list items count too. You can give effort with the model (`use opus, high effort` or `use opus (high effort)`) or separately (`run it with high effort`, `effort: low`, `set effort to max`).

The detector treats `use opus to fix haiku.py` and `Use opus. Haiku missed the bug last time.` as requests for Opus. Comparisons such as `use haiku vs opus` and conflicting requests get no model label. A separate task can follow a negation, as in `Don't add tests and use opus`. A phrase like `don't just go and use opus` stays negated.

The detector skips advice questions like `Should I use opus`, code, quoted lines, double and curly quotes, assistant lines marked with `●` or `⏺`, and hook output marked with `[model-picker]` or `model-picker:`. Nested curly quotes of the same kind can leave the outer text visible.

If model-picker misses a request, the launch loses the `your call` label. It can count toward the follow rate and trigger a line of advice. With `MODEL_PICKER_BUDGET_ENFORCE=1`, the recommendation may also drop to a cheaper model or lower effort near the cap. The model you launch stays the same.

The ask lasts until your next prompt. Agent notifications keep it and slash commands clear it. It is stored per session under `asked/` in the state dir (model and effort only, no prompt text), and not at all with `MODEL_PICKER_ASK=0` or `MODEL_PICKER_LOG=0`.
