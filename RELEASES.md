# Releases

## whts v0.5.0 (2027-01-02)

- **Update the `whts` CLI to 0.5.0 or newer.** Run `go install github.com/omriariav/whts-cli/cmd/whts@latest`. Version 0.4.0 does not have `messages --around`.
- **See what was said around a search hit.** After a search, `/whts` can take the message `id` and read that message with its neighbours, oldest first. `--max` counts every printed message, including the hit (default 11). `--around` cannot be combined with `--since`, `--until` or `--days`.
- **An old CLI now gets a clear stop.** If `whts chats --name` is missing, `/whts` tells you to update to 0.4.0 or newer, gives the install command, and stops.

## model-picker v0.10.2 (2027-01-02)

- **Short connection failures no longer pause launches after a prompt answers.** Three brief connection problems on agent launches used to pause launches for 10 minutes, even when prompts in between got answers. A prompt answer now clears that launch count when the last launch failure was a connection error. Timeouts still count: a short prompt that answers says nothing about long launch inputs.

## model-picker v0.10.1 (2026-12-30)

- **The report explains why savings may be lower.** When total, credited or net savings are positive in the summary, the text and HTML reports now warn that the cost of jobs redone on a stronger model is not deducted. The calculations are unchanged.

## x v3.1.0 (2026-12-30)

- **See who replied to or quoted a post.** With xcli v0.4.0 or newer, add `--replies` or `--quotes` to `/x:read`, alone or together with `--thread`. Replies cover the last 7 days across the conversation. On a reply you get only direct replies. Quotes of the exact post have no 7-day cutoff.
- **Each list is live, even for a cached post.** `--limit` defaults to 20 per list. X bills for returned posts and users, which can exceed the number shown. The skill flags incomplete results and can suggest which replies deserve an answer. Sending each answer still needs a separate preview and approval in `/x:post`.
- **Check download paths when updating xcli.** v0.4.0 replaces regular files after a successful download and rejects symlinks to files. See the [output rules](plugins/x/references/xcli.md#downloads) for scripts that use `--output`.

## model-picker v0.10.0 (2026-12-30)

- **The prompt hook recognizes more model requests and fewer passing mentions.** It now picks up `Can you run the search on haiku?` and ignores `Should I use opus for this`. It still misses some indirect requests, such as `Can you also use opus for the review?`. The hook never replaces an explicit model on the launch.
- **You can list models outside Claude as "seats".** `MODEL_PICKER_SEATS` takes `local:<model>` and `cli:<name>:<model>`. The default card file is `~/.config/model-picker/cards.json`. For each seat, include what it can do and whether it may receive company data. You can also list limitations, cost and latency. An optional routing file maps task types to seats or Claude tiers.
- **Shadow mode only.** Listing seats leaves recommendations unchanged. Model-picker never runs a seat. Each `seat_shadow` ledger entry shows the live recommendation alongside the routing file's pick and the router's pick, when available. From `plugins/model-picker`, run `python3 hooks/model_picker.py seats` to check your files.
- **With seats and logging enabled, the hook samples 1 in 5 eligible launches by default.** The hook skips launches with an explicit or pinned model. Explore, scout and Plan are eligible when they have neither. Set `MODEL_PICKER_SEATS_SAMPLE=1` to sample every eligible launch or `0` to turn sampling off.
- **With a usable seat card and an active router, each sampled launch adds one background router call.** It sends your task and card text to the router and counts toward estimated cost. A `command` router receives `"mode": "seats"` and must return an offered name in `{"choice": "<name>"}`.
- **The report counts router calls.** Set `MODEL_PICKER_ROUTER_PRICE` in dollars per 1,000 calls to see estimated router cost and net saving after deducting that cost from the saving credited to model-picker. In `--json`, `router_calls` counts all recorded calls. `router_launch_calls` counts only primary calls for launches the hook allowed.
- **The prompt hook limits how far it scans for closing curly quotes.** It stops at the next opening quote of the same kind, avoiding repeated scans of long prompts. The README explains how a missed model request can affect the follow rate, launch advice and budget recommendations.
- **The hooks run on Python 3.9 again.** Since v0.6.1 a line in the launch hook needed Python 3.12, so on an older `python3` (such as the macOS system one) the model-picker hooks exited without doing anything. After updating, those machines start getting launch checks and recommendations.

## whts v0.4.0 (2026-12-29)

- **Update the `whts` CLI to 0.4.0 or newer.** Run `go install github.com/omriariav/whts-cli/cmd/whts@latest`. Version 0.3.0 rejects the new `chats --name` flag.
- **You can give part of a chat name.** `/whts` looks for matching names first and asks you to choose if several match. It lists recent chats only if no name matches.
- **Invalid date ranges now give an error.** `--until` must be later than the start set by `--since` or `--days`. For one local day, use that date for `--since` and the next day for `--until`.

## find-session v1.2.2 (2026-12-28)

- **Search skips your current conversation.** When Claude Code or Codex supplies the session ID, `/find-session` leaves that conversation out, even with `--all`. To find it later, search from another session.
- **Codex guardian reviews are hidden by default.** Use `/find-session --include-subagents` to see them alongside other subagent sessions. This still skips the calling thread and its root conversation.
- **v1.2.1 added native plugin manifests for Codex, Grok and Cursor** and fixed the argument hint so strict YAML parsers can read it.

## x v3.0.6 (2026-12-28)

- **The plugin no longer installs the Claude Code Bash hook.** If you allow all `xcli` commands, Claude Code may run a write with `--yes` without a separate permission prompt, even outside the X skills. You also lose the hook’s prompt for local changes such as writing a file with `--output`.
- **The X skills still ask before writing.** They show you a preview and ask you to approve the exact text, target and action. Only then do they add `--yes`. Without that flag, `xcli` refuses to write to X.
- **You can add the hook yourself.** With xcli v0.1.2 or newer, follow the [xcli README instructions](https://github.com/omriariav/xcli#xcli-preview) to register `xcli guard claude-code` in `.claude/settings.json`.

## x v3.0.5 (2026-12-21)

- **The skills know about the post cache in xcli v0.2.0.** `xcli read` now answers from a local cache when the post was fetched in the last 7 days, with no request and no charge: by `read` itself, or by a `bookmarks`, `timeline`, `mentions`, `likes` or `search` listing when the post is plain (no reply, quote, repost or media). `/x:read` explains the line that marks a cached copy, says when the numbers on it were fetched, and uses `--no-cache` only when fresh numbers matter. `xcli cache stats` is pre-approved in `/x:read`; `xcli cache clear` still asks.
- **Cost notes use X's published prices.** The shared reference now gives the prices from X's pricing page ($0.005 per post, $0.010 per user, $0.001 for your own bookmarks, mentions and likes) and the rule that a resource is charged once per UTC day, next to the measured numbers.
- **Setup recommends xcli v0.2.0.** The minimum stays v0.1.2, and the OAuth 2.0 login still needs v0.1.5.

## x v3.0.4 (2026-12-20)

- **Setup asks for xcli v0.1.5 before an OAuth 2.0 login.** In v0.1.4 and older, `xcli auth login` opens the consent page on `api.x.com`, which answers HTTP 403 in the browser, so the login cannot complete. v0.1.5 opens it on `x.com`. `/x:setup` now says so and asks you to update first. The minimum for everything else stays v0.1.2.
- **`/x:bookmarks` knows that `--new` works with a folder.** `xcli bookmarks --folder ID --new` shows what is new in one folder, with a baseline per folder that is separate from the main one. This works in older xcli versions too; only the skill text was missing it. The skill also names the command that lists folder ids.

## skill-reviewer v1.1.1 (2026-12-18)

- **More review notes in `LEARNINGS.md`.** Lessons from recent reviews: false positives in `score.py` (references a skill owns but nothing points at, runtime files flagged as stale references, an output format written as plain prose or as a pass-through rule, an empty missing-fields list in D9), a duplicate recommendation in `cleaner_checks.py` that can pick the stale copy, and how to score a skill that wraps a CLI. No change to the skill's instructions or scripts.

## whts v0.3.0 (2026-12-17)

First version in this marketplace: `/whts` reads and searches your own WhatsApp Desktop chats on macOS through the read-only [`whts`](https://github.com/omriariav/whts-cli) CLI. Only you start it, it reads a bounded date range, and it stops when access is blocked. The files are a copy of the plugin in `whts-cli` at tag `v0.3.0`. Not affiliated with WhatsApp or Meta.

## x v3.0.3 (2026-12-17)

- **Link cost hint in `/x:post`.** X bills a post that contains a link far more than a plain post (measured on 2026-12-13: about $0.20 against about $0.01, one measurement from balance differences). With xcli v0.1.4 or newer the preview carries a `cost_hint` when the text has a link (each step of a thread). `/x:post` then says which part carries the link and the measured price, and adds the option "Post without the link" to the approval question. If you pick it, the link is removed, the text is counted and previewed again, and you approve again before anything is sent. It does not suggest moving the link into a reply, because nothing measured so far shows that a reply with a link costs less. If removing the link would leave a broken text, it treats the choice as an edit. With an older xcli the skill still notices links itself. `/x:api` points at the same hint for create-post requests, and `references/xcli.md` explains it.
- **Better write guard in xcli v0.1.4.** The hook runs `xcli guard`, and v0.1.4 improves it. Fewer false prompts: inline Python passed as a quoted heredoc is read, and the guard asks only if that code could run xcli, instead of asking because a folder is called xcli. It also closes gaps present in v0.1.3: code run by an interpreter behind another tool (`uv run python -`, `caffeinate python3 -c`), interpreter options that hid code on stdin, and a heredoc opened inside `$(...)`. Update to v0.1.4.
- **Setup.** The minimum stays xcli v0.1.2 (the write-guard hook); v0.1.4 or newer is recommended, and is needed for the link cost hint.

## x v3.0.2 (2026-12-13)

- **The learned voice is saved in the right place again.** `/x:post` loads the post skill by reading `SKILL.md`, so Claude Code did not fill in `${CLAUDE_PLUGIN_DATA}` there, and the skill fell back to a file inside the plugin cache, which an update deletes. The `/x:post` command now passes the data directory, and the skill uses it first, then the directory Claude Code fills in when it loads the skill directly, and only then the file next to `SKILL.md`, telling you that it will not survive an update. It never takes the directory from the shell variable `CLAUDE_PLUGIN_DATA`, which can belong to another plugin. The one-time copy from older locations is unchanged.
- **Approval questions show the content.** In at least one Claude Code surface `AskUserQuestion` shows only option labels and descriptions and rejects a `preview` field. `post`, `engage`, `dm` and `api` now show the full content in the message right before the question and repeat it in the question text (for a long thread: the part count and the first line of each part), never rely on option previews, and follow a free-text answer.
- **Measured costs.** Measured on 2026-12-13 from balance differences (approximate, the balance moves in whole cents): a post containing a link about $0.20; a plain post, each part of a 2-part thread, and a post with an uploaded video about $0.01 each; six engage writes (like, unlike, repost, unrepost, mute, unmute) plus one user lookup $0.07 in total; reading two posts with their expansions $0.03; `xcli balance` free. The link is the expensive part, and the skills say so before a post or thread that carries links. This replaces the single measurement in v3.0.1.
- **The hook in bypass-permissions mode.** Verified on 2026-12-13 with Claude Code 2.1.346: in a headless bypass-permissions run the hook's "ask" still stopped the write (it became a refusal) while a read ran. An interactive bypass-permissions session was not tested, and this is observed behaviour of one version, not a documented guarantee, so still review commands yourself there.
- **DM permission error.** `/x:dm` now recognizes the 403 `oauth1-permissions` error that X returns when the app lacks the Direct Messages permission, does not retry, and tells you how to fix it (app permissions "Read and write and Direct message" in the X developer portal, then a new access token and secret stored with `xcli auth setup`).

## x v3.0.1 (2026-12-13)

- **Writes cost money.** The shared reference said writes were cheap. They are billed from the same credit balance and can cost far more than a read: one post containing a link cost about $0.20 on 2026-12-13 (a single measurement; a post without a link, a reply, a like or a DM was not measured). Before a thread or a batch of writes the skills now state the likely total with the preview and report the balance afterwards; `/x:post` checks `xcli balance` before and after a thread of three or more parts. `post`, `engage` and `dm` may now run `xcli balance` (it costs nothing).
- **What the hook does in each mode.** Verified on 2026-12-13: in a normal interactive Claude Code session the hook's "ask" shows a permission prompt with the guard's reason, also when an allow rule covers all of `xcli`, and in headless runs (`claude -p`) the ask becomes a refusal. It was not tested in bypass-permissions mode, where Claude Code's documentation does not say what happens to a hook's "ask": treat such sessions as unguarded for X writes. The README and `references/xcli.md` now say so.

## x v3.0.0 (2026-12-11)

**Breaking:** the Python scripts are gone, the plugin now needs the `xcli` binary, and `/x:tweet` is now `/x:post`.

- **Rebuilt on `xcli`.** Every skill is a thin layer over [`xcli`](https://github.com/omriariav/xcli), a Go client for the whole X API v2 (all 276 operations from X's OpenAPI spec, plus curated everyday commands). `scripts/read.py`, `scripts/post.py`, `setup.sh` and `verify-setup.sh` are removed; the `requests-oauthlib` dependency is no longer needed.
- **Ten skills instead of two.** Existing: `/x:read` (now with `--thread`) and `/x:post` (the former `/x:tweet`, renamed, with no alias left; same approval workflow and voice learning; media, quotes, pre-split threads and delete). New: `/x:bookmarks` (latest N, or only what is new since the last run), `/x:timeline`, `/x:search` (recent and archive), `/x:user`, `/x:engage` (like, repost, bookmark, follow, mute, block, hide reply), `/x:dm`, `/x:api` (any other operation: lists, spaces, communities, trends, usage, media, compliance, webhooks, streams, community notes, ...) and `/x:setup`.
- **Real character counting.** `/x:post` counts with `xcli count`, which follows X's weighting (URLs 23, emoji and CJK 2). The "aim for 270" workaround and `char-counting.md` are gone, and so are the notes on the thread auto-splitter and shell-quote corruption: text always travels through a file, and threads are posted as pre-split parts with `xcli thread`.
- **`--yes` is your approval.** `xcli` sends nothing that changes data unless `--yes` is given. The skills pre-approve only read and preview commands (`xcli preview <command>` prints what a command would send and cannot send). For every write the skill shows you the preview and asks, then Claude Code shows its own permission prompt for the real command; this covers every non-GET operation in `/x:api`. The plugin also ships a Claude Code hook (`hooks/hooks.json`) that runs `xcli guard claude-code` before every Bash call, in any session where the plugin is enabled (outside the /x skills and in subagents too), even when your own settings allow `xcli`. It asks before an `xcli` command that sends with `--yes`, and before `xcli` commands that change local things without it (`--output FILE`, `auth setup|login|bearer|logout`, `spec update`); it stays silent for reads, `xcli preview` and commands that only mention xcli. It needs xcli v0.1.2 or newer and does nothing with an older or missing xcli. See it with `/hooks`. To turn it off, disable the plugin (which also removes the skills) or set `disableAllHooks: true`, which turns off every hook; Claude Code documents no way to disable a single plugin hook. Limits: it parses one command line and is best-effort, so it does not see an alias, function or variable defined in an earlier command, a script or Makefile target that runs xcli, or a renamed binary, and a deliberately obfuscated command can get past it; Claude Code does not document whether a hook's "ask" prompts in bypass-permissions mode; in dontAsk mode a write is denied rather than prompted. The control is your approval of the exact command (the skill's question, Claude Code's prompt, the hook's prompt); `xcli`'s refusal to write without `--yes` only guarantees that nothing is sent by accident. Reads through `/x:api` (`call`, generated commands) also prompt once.
- **Least-privilege auth.** OAuth 2.0 logins ask for the minimum and grow on request; `xcli auth check` shows what an operation needs without a network call, and auth errors carry the fix command. `xcli auth logout` needs `--yes`.
- **API credit balance.** `xcli balance` shows your remaining X API credit; the skills check it before large reads (bookmark-wide searches, archive searches) and report the difference afterwards.
- Shared rules (exit codes, cost, the `--yes` rule) live once in `references/xcli.md`.

**Migrating from 2.x**
1. Install `xcli`: `go install github.com/omriariav/xcli/cmd/xcli@latest` (the repo is public). The plugin needs xcli v0.1.2 or newer; `xcli version` shows which you have.
2. Credentials carry over: `xcli` reads the OAuth 1.0a keys the old plugin stored in the macOS Keychain (service `x-api`), or the `X_*` env vars. Check with `xcli auth status`.
3. One-time Keychain approval: macOS asks once per credential. If an `xcli` command fails with a Keychain approval error, run `XCLI_KEYCHAIN_TIMEOUT=0 xcli auth status` in your own terminal and choose "Always Allow". That approval is for macOS's `security` tool, and "Always Allow" lets any process running as you read the X keys without a prompt; clicking "Allow" each time is safer (unattended runs then fail), and `XCLI_CRED_BACKEND=env` with the `X_*` variables, set by you in your own shell, avoids the Keychain entirely.
4. Most operations, DMs and reading bookmarks work with the OAuth 1.0a keys. Only a few need OAuth 2.0 (creating and deleting bookmarks, some account, calls and spaces operations). `xcli auth check <operation>` tells whether one can run and the exact command to fix it, e.g. `xcli auth login --for bookmarks --client-id ID` (granted in small pieces: `--for`, `--add`, `--readonly`; presets in `xcli auth scopes`). The login opens a browser and you run it yourself; `/x:setup` explains it.
5. `/x:tweet` is now `/x:post`. Your learned voice (`LEARNINGS.local.json`) now lives at `${CLAUDE_PLUGIN_DATA}/LEARNINGS.local.json`, which survives plugin updates (the old copy inside the plugin directory did not). On first use `/x:post` looks for an old copy under `skills/tweet/` or `skills/post/` (current and previous plugin versions), copies it over and tells you; if it can't find one, copy the file there yourself.

## model-picker v0.8.2 (2026-11-23)

- **The monthly figure comes from a week only.** The report's "At this pace, about $X a month" now appears for `7d` only, not `24h`. Why: one busy day times 30 overstated it (on the author's ledger, 24h said about $1,142 a month while the week said about $673).

## model-picker v0.8.1 (2026-11-23)

- **The report leads with the saving.** `/model-picker:report` now opens with the saving credited to model-picker, in bold in the text and as a large figure at the top of the HTML page, with the number of agents behind it. For `24h` and `7d` it adds a monthly figure at that pace (left out under $1). If following model-picker cost more than the session model (it recommended stronger models), the line says so as an extra cost, never as a negative saving. The total difference (including agents whose own definition, your rules or your own pick chose the cheaper model) follows on the next line. Why: the saving was the last line of the summary, under the launch counts and the spend table.

## model-picker v0.8.0 (2026-11-22)

- **Router profiles and `/model-picker:router`.** Keep several router setups in the config (`MODEL_PICKER_ROUTER_PROFILES`: a hosted decisions API, a local model behind the `command` router, ...) and switch with one command. `/model-picker:router` lists the profiles and marks the current one; `/model-picker:router <name>` writes that profile's settings into the config (`null` removes a key), keeps every other key, and saves the previous file as `config.json.prev`. Optional `on_leave` / `on_select` shell commands run on a switch, for example to stop one local model server and start another; a failure is reported and the switch stays. A built-in `keywords` profile turns the router off. Why: switching routers meant editing several keys by hand, and forgetting one (say, the input level a hosted API may see) carried a setting over to the wrong router. Hooks read the config on every call, so a switch needs no restart; environment variables still override the file, and the command says when one does.

## model-picker v0.7.0 (2026-11-22)

- **Parallel launches no longer trip the router pause.** Launches sent in one message call the router at the same time; a router that answers one request at a time can time out on all of them together. Failures of calls that overlapped the last counted one now count once, so one burst can't pause the router for 10 minutes. Failures one after another still add up and pause as before.
- **The keyword fallback never argues a launch down.** When the keyword heuristic stands in for a router that failed, was paused or was unsure, model-picker no longer tells Claude that an Opus launch "reads as haiku". The heuristic is too rough for that: it would push judgment work (a deck, a review reply) to the cheapest model. With no router configured, its nudges are unchanged. Such launches are also no longer counted as not following the recommendation.
- **`command` router errors say why.** On a non-zero exit, the last line the command wrote to stderr is logged as `router_error` in the ledger (for example `server busy (503)`), so a failing router can be diagnosed; it is never shown to Claude. stderr goes to a temp file, so a helper the command leaves running can't hold the call open. The API-key command's stderr is still discarded, since it may echo secrets.

## model-picker v0.6.1 (2026-11-22)

- **A tenth yes/no question: synthesis.** The router questions (`MODEL_PICKER_ROUTER_QUESTIONS=shadow`) now also ask whether the agent must combine several sources into one synthesis, comparison or brief that someone will use to decide or act. A yes keeps read-only or simple work off haiku: it goes to sonnet/medium instead. Why: research briefs answered "read-only" and landed on haiku, though someone acts on the result. On 79 of the author's past launches not used to write the question (data not published), compared with a reviewer's pick, the right model went from 63 to 65 and no pick got worse.
- **Floor reminders name the rule.** A launch under a `MODEL_PICKER_FLOORS` minimum now names the rule or rules the task matched (`matches your MODEL_PICKER_FLOORS rule "review"`), not just the agent type.

## model-picker v0.6.0 (2026-11-19)

- **Yes/no router questions, in shadow.** With `MODEL_PICKER_ROUTER_QUESTIONS=shadow` (`openai-decisions` only), each routed launch also asks the decisions API nine yes/no questions about the task: simple? read-only? a review? needs expert judgment? large? leads other agents? render-and-check? a costly mistake? checked by tests? Plain rules map the answers to a model and effort (`routers.tier_from_answers`, following the guide's table; never fable), and the pick is logged as `shadow` next to the normal one, fitted to your tiers and floors, with the yes answers and latency. What you and Claude see doesn't change, and shadow failures never pause the router. The second call runs in parallel and may add at most 0.5 s; the API-key command still runs once. Launches that set a model are routed (and shadowed) only with `MODEL_PICKER_ROUTER_ON_EXPLICIT=1`. Why: decision models answer narrow questions better than one broad "which tier?" choice, and rules can be read, tested and backtested. On 50 of the author's past launches (data not published), compared with a reviewer's pick, the questions plus a summary line chose the right model 44 times and too weak a model once; one question on the description alone chose right 16 times and too weak 30 times.
- **`MODEL_PICKER_ROUTER_INPUT=summary`.** Sends the agent's description plus the prompt's opening `Task: … Stakes: …` line, never the rest of the prompt. Common emails, URLs, file paths and long tokens are scrubbed and the line is capped at 300 characters. Names are not detected, so keeping them out relies on the guide rule. A prompt without the line sends the description only.
- **Guide rule 8.** Open every Agent, teammate, or workflow agent() prompt with that `Task: … Stakes: …` line, describing kinds of material, never names, paths, data or secrets, and saying "low" when a mistake is easy to recheck. The keyword rules ignore its Stakes part, so consequences don't shift their pick.
- Tests: 383.

## model-picker v0.5.1 (2026-11-18)

- **A label when the router can't be used.** If the decisions API can't be reached or refuses the call (a gateway behind a VPN that is off, a timeout, an HTTP error), has no API key, or is paused after failing, a launch shows `model-picker: gpt-6-luna unavailable (timed out); keyword rules used`, and a prompt that would have been routed shows `model-picker: gpt-6-luna unavailable (unreachable, paused)`. Before, a failed call showed nothing until the third failure started a pause, and nothing during the pause, so a missing pick looked like a skipped one. The line that starts a pause still replaces the label. A router that answered, even unsure or unusably, gets no label. With `MODEL_PICKER_PROMPT_ROUTE=1` the prompt label shows once per natural break (the break stays open until the router answers, so mid-task prompts stay quiet); with `always`, on every prompt.
- A missing API key now keeps a prompt break open, like a connection failure, instead of closing it as if the router had answered.
- Tests: 348.

## model-picker v0.5.0 (2026-11-17)

- **The prompt line calls the router only at natural breaks.** With `MODEL_PICKER_PROMPT_ROUTE=1` the decisions API is called for a session's first prompt, the first after `/compact` or a resume, and the first after `MODEL_PICKER_PROMPT_ROUTE_IDLE` minutes (default 60) without a prompt, and not for mid-task prompts. Guide rule 7 says to switch the session model only at such breaks, so a mid-task pick was paid for and not acted on. In one working session the old behavior made 106 router calls, and the pick changed on 70 of 105 consecutive prompts. A break stays open until the router replies to an eligible prompt (an unusable reply also closes it), so a short reply, a slash command, a paused router or a connection failure doesn't use it up. `MODEL_PICKER_PROMPT_ROUTE=always` keeps the old every-prompt behavior. Launch routing is unchanged.
- Break state is stored per session under `prompt-breaks/` in the state dir (a timestamp and a flag, no prompt text). It is removed after a day idle.
- Tests: 338.

## model-picker v0.4.10 (2026-11-17)

- **High effort for work that's costly to get wrong.** Guide rule 1 now says `high` for subtle or costly-to-get-wrong work that no automatic check covers (reviews that gate a merge, security, debugging a hard failure), not only after a model fell short, and to take the higher of model-picker's effort and this rule's. In v0.4.9 such work defaulted to `medium` now that Claude passes effort explicitly instead of inheriting the session's.
- **Effort floors.** `MODEL_PICKER_FLOORS` values can name an effort: `{"review": "opus/high"}`. A matching launch is recommended at least that model and effort; a stronger model meets the floor at any effort (guide rule 3), and a floor never lowers either. If the floor's model isn't available here, the nearest available one stands in (a weaker stand-in needs at least high). An explicit launch below the floor, including one with no effort set, is reminded of your rule. A floor that only raised effort doesn't take model-picker's credit for the model, and the stamp compares effort whenever a floor set it.
- Step-downs to a weaker available model keep an effort above `high` (`xhigh`, `max`) instead of capping it at `high`.
- Tests: 325.

## model-picker v0.4.9 (2026-11-17)

- **You asked for it.** When your prompt names a model or effort (`run the search on haiku`, `use opus at high effort`), Claude follows it (the guide says your ask wins) and model-picker labels it, without ever steering a launch from its own reading of the prompt: a launch on the model you asked for gets no advice, its stamp ends `· your call (opus/high effort); gpt-6-luna said sonnet/medium`, the report lists it as your pick (outside the follow rate, savings not credited to model-picker), and the router's prompt line ends `· you asked for opus`. Detection is narrow: a verb must come first, and questions, negations, code, double and curly quotes, quoted lines and pasted model-picker output are skipped; any second model named means no pick; an effort-only ask doesn't mark launches. Stored per session under `asked/` (no prompt text); slash commands clear it, agent notifications keep it; off with `MODEL_PICKER_ASK=0` or `MODEL_PICKER_LOG=0`.
- **Guide: pass `effort` too.** Rule 1 now says to pass an explicit `model` and `effort` on every launch, as an explicit instruction: `low` for haiku-row side work, `medium` otherwise, `high` where the guide's effort rules say so, model-picker's recommendation when it gives one, and the user's ask above all. Claude Code only lets Claude set a subagent's effort when instructions ask for it, so without this rule subagents inherited the session's effort.
- Labels: the prompt line and the verbose launch note name the recommender the way the stamp does (`gpt-6-luna`, `command router`, `keyword rules`).
- Docs: by default a launch that sets a model is judged by the keyword rules; the router judges it only with `MODEL_PICKER_ROUTER_ON_EXPLICIT=1`.
- Tests: 310.

## model-picker v0.4.8 (2026-11-17)

Follow-ups to the v0.4.7 router pause. Each kind of call now keeps its own count, so "3 in a row" is true for what it pauses:

- **Prompt line:** every prompt failure counts, timeouts included; 3 in a row pause the prompt line. A prompt answer clears it. Before, connect failures and timeouts went to separate counts, so alternating them took up to 5 slow prompts.
- **Agent launches:** every launch failure counts; 3 in a row pause launches (they use the keyword rules meanwhile, and the prompt line keeps asking). Only a launch answer clears it. Before, a short prompt answered in time cleared everything, so with long launch input (`MODEL_PICKER_ROUTER_INPUT=full`) launches that kept timing out never paused.
- **Everything:** connection failures and rejections from either kind of call also count toward pausing all router calls, as in v0.4.7; any answer clears that count. Unlike v0.4.7, launch timeouts no longer pause the prompt line. When two pauses start on the same call you get one line, and a pause line says whether the other kind of call is already paused.
- **Stamps show effort and the verdict.** With `MODEL_PICKER_STAMP=1` the stamp now says the effort the subagent ran at (from its transcript, else the launch's `effort`) and whether the launch followed the recommendation, naming who made it: `[model-picker] general-purpose ran on claude-opus-5-5 at high effort · 120K tokens · ~$0.41 · ✓ followed gpt-6-luna (opus/high)`. Other endings: `✓ model as … recommended (opus/high), effort differs`, `✗ … recommended sonnet/medium`, `keyword rules only guessed …` (no confident pick), `no model set; … recommended …` (the launch inherited the session model, so it isn't judged, matching the report's follow rate), or nothing for agents pinned by their definition. Effort is compared only when a router chose it; the keyword rules name a model only. Launch records now keep the requested `effort`.
- v0.4.7 notes corrected: with the default `MODEL_PICKER_ROUTER_TIMEOUT` (3 s) launches get about as long as prompts; raising it (up to about 6 s, the launch hook's cap) lets a slower router keep serving launches.
- Tests: 285.

## model-picker v0.4.7 (2026-11-17)

- **Router pause.** A router that can't be reached no longer slows every prompt and launch. After 3 failures in a row (connection errors, timeouts, HTTP errors, or a router/key command that exits non-zero) router calls pause for 10 minutes (`MODEL_PICKER_ROUTER_PAUSE`, minutes, capped at a day; `0` never pauses), with one line telling you so. A rejected request that a retry can't fix (HTTP 400/401/403/404/405/407) pauses at once and points at the key and header settings. While paused, launches use the keyword heuristic (`source: heuristic (router paused: …)`) and the prompt line isn't shown. Prompts get 3 s in all (2.5 s per request); launches get `MODEL_PICKER_ROUTER_TIMEOUT` (default 3 s) per request. So 3 prompt timeouts in a row pause only the prompt line, which shows nothing on a timeout anyway, and launches keep asking the router; a router slower than 3 s then still serves launches only if you raise `MODEL_PICKER_ROUTER_TIMEOUT` (up to about 6 s, the launch hook's cap). After a pause, calls try again: a success clears the count, and a failure of the same kind (can't reach vs rejected) pauses again without a new message. A malformed answer or a missing API key doesn't count (neither costs any time). State is shared by all sessions and both hooks, under a lock, in `router-health.json` in the state dir (written even with `MODEL_PICKER_LOG=0`; delete it to retry at once), with one entry per router fingerprint: a hash of the router, key and header settings and of the key itself, so sessions with different keys don't share a pause. Failures older than one pause are forgotten, and entries idle for a day are dropped. The `route` CLI behind `/model-picker` honors a pause but never starts one.
- The ledger's state dir now also honors `MODEL_PICKER_STATE_DIR` from the environment when the config passed in lacks it.
- Tests: 264.

## model-picker v0.4.6 (2026-11-16)

- **Followed, by direction.** `/model-picker:report` splits launches that didn't follow the recommendation into "went to a stronger model" and "went to a cheaper one". Going stronger is often deliberate (a stated reason, a user rule) and costs money; going cheaper saves money but is the risky direction. A low follow rate made mostly of deliberate upgrades no longer reads like ignored advice.
- **Your own minimum models: `MODEL_PICKER_FLOORS`.** JSON `{"pattern": "tier"}`, e.g. `{"review": "opus"}`. A launch whose description or agent type matches is recommended at least that tier, so a standing rule like "reviews run on Opus" counts as followed instead of being nudged down; savings on such launches are listed under your rule, not credited to model-picker. A plain word matches at a word start (`review` matches "reviews", not "preview"); anything else is a regex. A floor never lowers a recommendation.
- **Tie-break in the guide.** When a task fits more than one row, pick the row for its hardest part: slides rendered and checked by eye are a vision loop (Opus), not just slides (Sonnet).
- **The router's pick for each prompt: `MODEL_PICKER_PROMPT_ROUTE=1`** (off by default). After each prompt you see one line with the decisions API's raw answer, e.g. `model-picker: gpt-6-luna → sonnet/high (0.96, 521 ms)`: no heuristic fallback, no floors. Shown to you only; Claude doesn't see it. Needs a configured router; only the prompt's first 200 characters are sent to it, whatever `MODEL_PICKER_ROUTER_INPUT` says (3 s budget; nothing is shown if it doesn't answer). Slash commands, agent notifications and replies under three words are skipped. Each pick is logged without the prompt text, and the report counts them.
- Tests: 226.

## model-picker v0.4.5 (2026-11-16)

`/model-picker:report` now also writes an HTML report and opens it in the browser: headline tiles (subagent spend, cost at the session model, saving credited to model-picker, follow rate), recommended vs launched models, spend by model, and who gets credit for each saving. It is one self-contained file (no scripts, fonts or network requests), owner-only (`0600`), at `~/.config/model-picker/report.html` (or under `MODEL_PICKER_STATE_DIR`), and follows the system light/dark mode. CLI: `model_picker.py report <period> --html [--out PATH] [--open]`.

## model-picker v0.4.4 (2026-11-16)

Fix: stamps for background agents never reached anyone. Claude Code runs most agents in the background, and their stamp was only a SubagentStop `systemMessage`, which Claude never receives and the user didn't see.

- Background stamps are now queued when the agent finishes and delivered on the session's next turn through a new UserPromptSubmit hook, which also fires when the agent's result notification arrives. Claude gets the stamp next to the agent's report, with a rule to name that model.
- Queued stamps live in a small `pending-stamps.jsonl` (kept 24 h), read in full under a lock: each is delivered exactly once to its own session (8 racing turns tested), a resumed agent's newer stamp is delivered again, and a failed bookkeeping write delivers nothing rather than repeating on every prompt. With `MODEL_PICKER_LOG=0` the stamp falls back to a plain user-visible line. Off unless `MODEL_PICKER_STAMP=1`. Stamps don't carry over after `/clear` or into a new session.
- Agent launches are never recommended `local`. By the time the launch hook runs, Claude is already launching a tool-using agent, and guessing "call ask_local instead" from a one-line description sent tool work to a model with no tools (found in a real session: Jev picked `local` at 0.60 for what was a code-and-git task; three rounds of text-matching rules couldn't make that guess safe). The local tier is offered where the choice is still open: the session rules ("before launching an agent, consider ask_local for pasted text") and `/model-picker:model-picker`, where a `local` pick below 0.75 confidence falls back to a Claude tier.
- `ledger.read()` skips rotated files older than the requested window by their name; a tail-read edge case no longer drops a complete record.
- Smoke-tested three times in real headless sessions: a background Haiku agent's stamp was quoted verbatim by Claude when its result arrived.
- Tests: 190 (incl. 27 launch prompts that must never get `local` even when the router answers `local`).

## model-picker v0.4.3 (2026-11-16)

Fix: `/model-picker:report` output rendered as one run-together paragraph in Markdown views. The summary is now a bullet list with a bold title, blank lines around the table, and the not-credited breakdown nested under the credited saving. Tests: 162.

## model-picker v0.4.2 (2026-11-16)

Fixes from a post-release review of v0.4.1's `MODEL_PICKER_TIERS`.

- A missing tier now goes to the next *stronger* available tier, keeping effort; stepping down at high effort only happens when nothing stronger exists (e.g. Fable not enabled → Opus high). Previously a missing Sonnet went to Haiku.
- The local tier is only advertised (session rules, workflow advice, recommendations) when `local` is in the allowed tiers.
- Workflow advice lists only available tiers instead of always naming Fable.
- `enforce` mode now also denies an explicit launch on an unavailable model; agents pinned to an unavailable model get a note (deny in `enforce`) with the `model` to pass instead.
- A `MODEL_PICKER_TIERS` value naming no Claude tier is ignored with a session warning instead of silently allowing every tier; non-string list items no longer crash the hook.
- New opt-in `MODEL_PICKER_ROUTER_ON_EXPLICIT=1`: the router also judges launches that already set a model (about 0.7 s each), so the follow rate and credited savings reflect a real verdict instead of mostly "unjudged".
- Pre-merge review fixes: session rules describe the step-up rule; a launch denied in `enforce` and retried counts once; a model name that merely contains "local" is not the local tier.
- Tests: 159.

## model-picker v0.4.1 (2026-11-16)

Respect the models an environment can actually launch.

- New `MODEL_PICKER_TIERS` (e.g. `haiku,sonnet,opus`) for setups where a tier isn't enabled, such as Claude Code accounts without Fable. Missing tiers are never recommended, never offered to the decisions API, and the session rules name them.
- Work meant for a missing higher tier goes to the next tier down at high effort (Fable-level work: Opus at high effort), following the guide's "change effort before changing models"; a missing cheaper tier moves up and keeps its effort.
- An explicit launch on an unavailable tier gets a note with the available alternative instead of a silent failure.
- Default unchanged: all tiers. Tests: 137.

## model-picker v0.4.0 (2026-11-16)

Model stamps and a bundled local-model tool.

- `MODEL_PICKER_STAMP=1`: each subagent result is stamped with the model that actually answered, read from its transcript (not self-reported), plus tokens and cost, e.g. `[model-picker] web-fetch ran on claude-haiku-5-5 · 13K tokens · ~$0.001 (~$0.055 on opus)`. Foreground agents are stamped when the `Agent` call returns (new PostToolUse hook, visible to you and to Claude); background agents when they finish. Never twice.
- `MODEL_PICKER_STAMP_REPLIES=1` (opt-in) asks Claude to end every reply with its model id.
- New bundled MCP server with `ask_local` and `list_local_models`, backed by Ollama (stdlib only). Setting `MODEL_PICKER_OLLAMA_MODEL` turns on the `local` tier, so tool-free text work goes to a $0 local model instead of a subagent. Answers carry a stamp; calls are logged (no prompt or answer text) and reported with their Haiku-price equivalent.
- Clear errors when no model is configured (lists installed models) or Ollama is down; `MODEL_PICKER_OLLAMA=0` hides the tools.
- The local tier is never recommended for work that names a file, path, URL, PR, ticket, doc or page: `ask_local` only sees text pasted into its prompt.
- Robust MCP server: malformed requests get JSON-RPC errors instead of killing it, and Ollama HTTP errors (e.g. a model not pulled) are reported as such, not as "not reachable".
- When the recommendation is only the "opus when unsure" fallback, it no longer judges an explicit model: no upward nudge, no "not followed", and the saving is listed as unjudged rather than credited or blamed. Plain reading verbs (read, first line, look up, check whether) now count as Haiku work.
- Verified in real headless Claude Code sessions: `ask_local` registers as `mcp__plugin_model-picker_local__ask_local`, and a foreground Agent launch produced the decision, usage, and stamp records, with Claude naming the stamped model.
- Tests: 124 (from 85), including a JSON-RPC session against a mock Ollama, malformed requests, HTTP 404s, stamp placement for foreground, background and unknown-shape agents, and session-rule injection.

## model-picker v0.3.0 (2026-11-16)

Visibility: what model-picker decided, which models ran, and what that saved.

- Local ledger at `~/.config/model-picker/log.jsonl` (mode 600, rotated at 5 MB; nothing leaves the machine). Every checked launch logs the agent type, short description (never the prompt), the chosen or inherited model, the recommended tier and effort, what decided it (decisions API or heuristic) with confidence and latency, and whether the recommendation was followed.
- New SubagentStop hook reads each finished subagent's transcript, counts tokens once per API message (input, output, cache reads, 5-minute and 1-hour cache writes), and joins them to the launch via the transcript's `toolUseId`.
- Cost and estimated saving per subagent: priced at its actual model and at the session model (as of launch) it would otherwise have inherited, using Claude API list prices (Haiku's >100K-prompt tier included). Local models count as $0. Override prices with `MODEL_PICKER_PRICES`.
- Honest attribution: only subagents that followed model-picker's recommendation, on a model their own definition didn't already set, are credited. Definition-pinned agents, ignored recommendations, inherited models, and unrecorded launches are shown separately.
- `/model-picker:report [today|24h|7d|30d|all]` (and `model_picker.py report --json`): launches, explicit-model and follow rates, model mix, router hit rate/latency/confidence, spend by model, and estimated saving.
- `MODEL_PICKER_VERBOSE=1` prints a one-line note per launch and per finished subagent. `MODEL_PICKER_LOG=0` turns the ledger off; `MODEL_PICKER_STATE_DIR` moves it.
- Ledger writes are flock-serialized with 0600 files in a 0700 directory; rotated files keep the newest 10. Resumed subagents and enforce-mode retries are counted once.
- Tests: 85 (from 47), including real-format transcripts, streamed-duplicate dedupe, cache-write pricing, rotation, attribution, and review regressions; tests never touch the real ledger.

## model-picker v0.2.0 (2026-11-16)

Decisions-API routing and a local-model tier.

- `MODEL_PICKER_ROUTER`: `openai-decisions` ([OpenAI](https://developers.openai.com/api/docs/guides/decisions), or any LiteLLM gateway serving `/v1/decisions`, which covers [TypeSafe Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev)), `google-decisions` ([Gemini](https://aistudio.google.com/docs/decisions-api)), or `command` (any executable). Each asks for a tier and an effort level; low confidence or any error falls back to the keyword heuristic and never blocks a launch. Recommendations now include effort and the source that decided.
- Privacy default: only the agent's short description is sent (`MODEL_PICKER_ROUTER_INPUT=description`); `brief`/`full` are opt-in. Extra headers and request metadata are configurable for gateway attribution and redaction.
- `MODEL_PICKER_LOCAL_HINT` adds a `local` tier for pure text work that needs no tools or files.
- Settings can live in `~/.config/model-picker/config.json` (environment wins); API keys only from the environment or `MODEL_PICKER_ROUTER_API_KEY_CMD`.
- `hooks/model_picker.py route "<task>"` CLI; the skill uses it for per-request recommendations.
- Agent hook timeout raised to 10 s to fit a router call (router timeout defaults to 3 s).

## model-picker v0.1.0 (2026-11-16)

New plugin: applies Anthropic's [Which Claude model should you build with?](https://claude.dev/blog/which-claude-model-should-you-build-with/) guidance (2026-11-09).

- SessionStart hook injects model/effort rules from `guide.md` (model by task, effort before model, fan-out limits, switch at natural breaks).
- PreToolUse hook on `Agent`/`Task` flags launches without a `model` and models two or more tiers off the task. Skips `fork` and agents whose definition pins `model`.
- PreToolUse hook on `Workflow` flags `agent()` calls without a `model`.
- `MODEL_PICKER_MODE`: `advise` (default), `enforce`, `off`. `MODEL_PICKER_INJECT=0` disables injection.
- `/model-picker:model-picker <task>` gives a per-request recommendation; with no argument it loads the rules (Codex/Grok/Cursor fallback).
- `model-picker:scout`: Haiku read-only agent for search and log reading.
- Agents whose definition pins `model` are found through `installed_plugins.json`, org-synced plugins, and `$CLAUDE_PROJECT_DIR/.claude/agents`, matched by frontmatter `name`.
- Regression tests in `plugins/model-picker/tests/`.

## copy v2.4.1 (2026-11-15)

Fix: `/copy:slack` writes Slack's own composer markup on the mixed/prose path, aligned with Slack's help pages ([Format your messages](https://slack.com/help/articles/202288908-Format-your-messages-in-Slack), [Format your messages with markup](https://slack.com/help/articles/360039953113-Format-your-messages-in-Slack-with-markup)).

- Previously the rules covered only bold, links and tables, so the model improvised the rest (for example `•` bullets).
- Explicit rules for bold `*text*`, italic `_text_`, strikethrough `~text~`, inline code, code blocks and `>` quotes, plus "never" forms (`**bold**`, `~~strike~~`, `#` headings, `<url|text>`).
- Bulleted lists use `- ` (never `•` or `* `), numbered lists use `1. `, and lists stay flat. Headings become a `*bold*` line.
- @mentions don't resolve on paste. The confirmation now lists them and tells the user to retype each one and pick it from autocomplete.
- Added a sample paste, and kept the note that markup renders only with "Format messages with markup" enabled (now with its location in Preferences).
- Native manifests (Codex/Grok/Cursor) and the generated `copy-slack` skill regenerated via `scripts/sync-native-manifests.py`.

## natbag v1.2.3 (2026-08-21)

Bugfix: SSL fallback for Python installs without a CA bundle.

- python.org macOS Python builds ship with an empty certificate store until `Install Certificates.command` is run. When such a build owns `python3` on PATH, every data.gov.il request failed with `CERTIFICATE_VERIFY_FAILED`, and the daily snapshot hook swallowed the error — history silently stopped accumulating.
- New shared `scripts/ssl_fallback.py` used by `snapshot.py` and `query_flights.py`: when the interpreter's default trust store is usable (including capath-based stores that report zero cached CAs), requests keep stdlib default behavior untouched; otherwise the first working CA bundle is used — `certifi` if importable, then OS bundles for macOS/BSD, Debian/Ubuntu, RHEL/Fedora, and openSUSE. Missing or corrupt bundles fall through to the next candidate, the resolved context is cached per process, and if nothing is usable a one-line actionable hint goes to stderr. No new hard dependencies.
- The SessionStart snapshot hook now logs to `~/.natbag/snapshot.log` (size-capped) instead of `/dev/null`, so the next failure class leaves a trace instead of silently stopping history accumulation.
- Native manifests (Codex/Grok/Cursor) regenerated via `scripts/sync-native-manifests.py`.

## Native multi-CLI marketplace support (2026-08-14)

The marketplace now ships first-class manifests for Claude Code, Codex, Grok, and Cursor:

- Claude Code: `.claude-plugin/marketplace.json` and per-plugin `.claude-plugin/plugin.json`.
- Codex: `.agents/plugins/marketplace.json` and per-plugin `.codex-plugin/plugin.json`.
- Grok: `.grok-plugin/marketplace.json` and per-plugin `.grok-plugin/plugin.json`.
- Cursor: `.cursor-plugin/marketplace.json` and per-plugin `.cursor-plugin/plugin.json`.

`scripts/sync-native-manifests.py` discovers new Claude marketplace entries automatically, infers presentation metadata, generates the three additional catalogs, wraps command-only plugins as Codex skills, and offers `--check` for CI-style drift detection. `copy` v2.4.0 adds generated Agent Skill forms of its eight commands, `coacher` v0.3.0 adds a portable skill plus Cursor always-on rule, `natbag` v1.2.2 refreshes its daily snapshot from the invocation workflow when hooks are unavailable, and `find-session` v1.2.1 fixes strict YAML parsing for its argument hint.

## Marketplace rename (2026-08-14)

The repository and root marketplace were renamed from `omri-cc-stuff` to `omri-marketplace` to reflect support for multiple AI coding agents. Use `omriariav/omri-marketplace` for new installs; existing GitHub links redirect to the new repository. Individual plugin names and versions were unchanged by the rename.

For Claude Code and Codex, this is an identity migration: a plugin installed as `x@omri-cc-stuff` is distinct from `x@omri-marketplace`. Existing users should migrate in this order:

1. Register `omriariav/omri-marketplace` with the relevant plugin manager.
2. Reinstall each existing plugin under its new `plugin@omri-marketplace` ID.
3. Verify the new installation and preserve the previous enabled/disabled state.
4. Remove the corresponding `plugin@omri-cc-stuff` registrations, keeping plugin data where the manager supports it.
5. Remove the obsolete `omri-cc-stuff` marketplace source.

See the README for Claude Code, Codex, and Grok registration commands.

## find-session v1.2.0 (2026-06-24)

New feature: `/find-session` now searches **Codex** transcripts alongside Claude Code sessions.

- Codex sessions (`~/.codex/sessions/<Y>/<M>/<D>/rollout-<ts>-<uuid>.jsonl`) are scanned in the same pass as Claude Code sessions. Results from both sources are interleaved by recency, each tagged with its source and the correct resume command (`codex resume <uuid>` vs `claude --resume <uuid>`).
- New flags: `--source claude|codex|both` (default `both`, with shorthand `--claude` / `--codex` / `--both`) to scope by source, and `--include-subagents` to include Codex subagent sessions (guardian auto-review judges and spawned children) that are otherwise excluded as non-resumable noise.
- Codex previews show the first genuine user message — injected `role: user` boilerplate (`# AGENTS.md`, `<environment_context>`, `<skill>`, `<turn_aborted>`, `<<ccr:`) is filtered from both the preview and keyword matching. Codex has no `/rename`, so Codex results are always preview-based.
- Current-project scope resolves Codex sessions by the `cwd` recorded in each transcript's `session_meta`, skipping non-matching files after a single line read (the default path stays ~1s). Cross-project `--all` keyword search uses a `ripgrep`/`grep` pre-filter over Codex transcripts (graceful fallback to a full scan when neither tool is present).
- `--json` output gains a `source` field and a per-result `resume_cmd`.
- Claude Code session parsing is unchanged (verified against the prior release).

## natbag v1.2.1 (2026-06-03)

New plugin — added to the marketplace by migrating `omriariav/natbag-skill` in via `git subtree` (full commit history preserved).

- Ben Gurion Airport (TLV) live flight data, destination weather, and historical delay analysis. `/natbag` shows departures, arrivals, specific flights, status, destination weather, and accumulated on-time/delay history.
- New entry in the root `marketplace.json` (`source: ./plugins/natbag`). The marketplace's first plugin with hooks (SessionStart snapshot + PreToolUse freshness guard); both use `${CLAUDE_PLUGIN_ROOT}` and resolve correctly under the monorepo layout.
- Runtime history accrues in `~/.natbag/flights.db` (install-independent), so existing data carries over untouched.
- Dropped the imported repo's redundant nested `.claude-plugin/marketplace.json` (the monorepo reads only the root manifest).
- The standalone `omriariav/natbag-skill` repo is now deprecated and points here. If you had it installed, uninstall it to avoid double-firing the SessionStart hook.

## coacher v0.2.0 (2026-06-03)

Moved into the marketplace as a local plugin — was previously listed in `marketplace.json` as an external `url` source pointing at `omriariav/claude-coacher`; now vendored locally via `git subtree` (history preserved).

- `marketplace.json` entry flipped from the git URL to `source: ./plugins/coacher`. No behavior change: still injects the SessionStart collaborator frame and provides `/coacher:status`, `/coacher:audit`, `/coacher:reset`, `/coacher:rant`.
- Dropped the imported repo's redundant nested `.claude-plugin/marketplace.json`.
- The standalone `omriariav/claude-coacher` repo is now deprecated and points here. If you had it installed from there, reinstall as `coacher@omri-marketplace` to avoid double-firing the SessionStart hook.

> Marketplace housekeeping: the root `plugin.json` no longer carries a `version` field — versioning is strictly per-plugin (Claude Code keys installs on each plugin's own version, namespaced by marketplace; the root version drove nothing).

## claude-reviewer v1.2.0 (2026-05-28)

New feature: fleet-level skill-cleaner signals on every config audit.

- Companion to `skill-reviewer v1.1.0`. Where `/skill-reviewer` surfaces skill-cleaner signals **per-skill**, `/claude-reviewer` now surfaces them **fleet-wide** across the audited scope. Every `/claude-reviewer [project]` or `/claude-reviewer --global` invocation now includes a `## Skill Fleet Audit` section in its report with:
  - **Fleet budget** — total always-loaded description tokens across all skills in scope vs cap (default `2%` of `200,000`-tok context = `4,000` tok). Pressure: `OK` / `WARN` / `OVER`.
  - **Description trim candidates** — every skill with description ≥ heavy threshold (default 120 tok), sorted by token cost.
  - **Duplicates** — every skill name that appears in multiple roots, with keep-priority `plugin > personal > repo`.
  - **Unused candidates** — opt-in via `--with-logs`. Conservative path-only scan of `~/.claude/projects/*.jsonl` for any skill in scope. Candidate signal only.
- New script: `scripts/fleet_audit.py`. Flags: `--global`, `--root` (repeatable), `--with-logs`, `--months`, `--context-tokens`, `--budget-percent`, `--heavy-threshold`, `--json`.
- Read-only — the script informs; per-skill trims flow through `/skill-reviewer --fix <skill>`.
- `argument-hint` exposes `--with-logs`; `SKILL.md` adds Phase 4 Step 1 documenting the integration; `references/report-template.md` adds the `## Skill Fleet Audit` section between Inventory and Scores (in both project-mode and global-mode templates).
- Same fixes applied as `cleaner_checks.py` from `skill-reviewer v1.1.0`: tolerant YAML block-scalar parsing, `os.walk` directory pruning, realpath-deduped scanning.

## skill-reviewer v1.1.0 (2026-05-28)

New feature: every per-skill review now surfaces skill-cleaner signals.

- Adapts the [skill-cleaner methodology by @steipete](https://github.com/steipete/agent-scripts/blob/main/skills/skill-cleaner/SKILL.md) for Claude Code as **per-skill checks**, not a separate audit mode. Every `/skill-reviewer <skill>` invocation now includes a "Skill Cleanliness Signals" section in its report with:
  - **Description budget** — token cost for the target skill (`ceil(utf8_bytes/4)`) vs cap (default `2%` of a `200,000`-token context). Flags `CANDIDATE for trim` above the heavy threshold (default 120 tok).
  - **Duplicates** — scans all skill roots for other copies of the same skill name; suggests which to keep via `plugin > personal > repo` priority.
  - **Usage evidence** — opt-in via `--with-logs`. Conservative path-only scan of `~/.claude/projects/*.jsonl` for transcript paths like `skills/<name>/SKILL.md`. Candidate signal only.
- New script: `scripts/cleaner_checks.py`. Flags: `--root` (repeatable), `--with-logs`, `--months`, `--context-tokens`, `--budget-percent`, `--heavy-threshold`, `--json`.
- Read-only — the script informs; fixes still flow through `/skill-reviewer --fix <skill>`.
- `argument-hint` exposes `--with-logs`; `SKILL.md` adds the integration step as Phase 5, Step 1; `references/report-template.md` adds the section between Inventory and Scores.
- **Fleet-level audits** (totals across all skills, all-duplicates-at-once, all-unused) will land separately as an addition to `/claude-reviewer`, whose scope already covers the whole `.claude/` setup.

## x v2.1.2 (2026-05-27)

Maintenance — no behavior change.

- `/x:read` and `/x:tweet` command files collapsed into **thin pointers** to their respective `skills/<name>/SKILL.md`. The skills are now the single source of truth for both commands; the previously duplicated workflow prose (which had to be hand-synced on every change, e.g. the v2.1.1 URL-counting fix) is gone. Commands instruct the model to resolve `scripts/...` paths relative to the skill directory.

## gdoc-math v1.0.2 (2026-05-27)

Maintenance — no behavior change.

- Trimmed the `SKILL.md` frontmatter `description` (tightened the opening line and compressed the NOT-for clauses) to cut always-loaded prompt-budget cost. All trigger phrases preserved.

## skill-reviewer v1.0.1 (2026-05-27)

Maintenance.

- Trimmed the `SKILL.md` frontmatter `description` (dropped the inline dimension list — documentation, not a trigger) to reduce always-loaded prompt-budget cost.
- Fixed broken YAML in the `SKILL.md` frontmatter: `argument-hint` was unquoted and began with `[`, which a strict YAML parser reads as a flow sequence and rejects. Now single-quoted (matching the sibling reviewer skills). Surfaced by Codex review of this PR.

## claude-reviewer v1.1.1 (2026-05-27)

Maintenance — no behavior change.

- Trimmed the `SKILL.md` frontmatter `description` (dropped the rubric-stats clause) to reduce always-loaded prompt-budget cost. Trigger phrases unchanged.

## copy v2.3.1 (2026-05-27)

Maintenance — no behavior change.

- Removed an orphaned legacy unified-router command (`.claude/commands/copy.md`) that sat in a non-loading location and duplicated the eight split `/copy:*` commands. No effect on the active command surface.

## gdoc-math v1.0.1 (2026-05-25)

Docs/example only — no pipeline changes.

- **Bundled example swapped** to a general math showcase: `examples/math-demo.md` (quadratic formula, Euler's identity, finite + geometric series, the derivative limit, the Gaussian integral, Pythagoras). Replaces the ML-specific `laplace-smoothing.md` sample so the demo reads as broadly recognizable math.
- `SKILL.md` and `README.md` updated to point at the new sample.

## gdoc-math v1.0.0 (2026-05-25)

New plugin. `/gdoc-math` converts a Markdown file containing LaTeX math into a **native Google Doc whose equations are real, editable equation objects** — solving the gap that `/copy:gdocs` (Paste from Markdown) and Google's own "Export to Docs" can't: both leave `$...$` / `$$...$$` as literal text.

### How it works
```
markdown+LaTeX  →[pandoc]→  .docx (OMML)  →[gws drive upload + convert --to docs]→  Google Doc
                                                                └─ intermediate .docx auto-trashed
```
pandoc renders LaTeX into Office MathML; Google Drive imports OMML as native, editable equations. Verified by round-tripping the converted Doc back to `.docx` — equations return as `m:oMath` objects with zero embedded images.

### Features
- Inline (`$…$`), display (`$$…$$`), and `\(…\)` / `\[…\]` math.
- Input modes: a `.md` file path, inline content, or the last math-bearing content in the conversation.
- `--name` (Doc title), `--folder` (target Drive folder), `--keep-docx` (debug).
- Optional `default_folder_id` in `config.json`; empty by default (My Drive root), never required.
- Ships a runnable sample at `examples/laplace-smoothing.md`.

### Requirements (verified by `verify-setup.sh` at Step 0)
- `pandoc` — `brew install pandoc`
- `python3` — parses `gws` output (default on macOS)
- `gws` ([Google Workspace CLI](https://github.com/omriariav/workspace-cli)), authenticated for Drive — `go install github.com/omriariav/workspace-cli/cmd/gws@latest`, then `gws auth login`

### Notes
- Simple fractions/subscripts/Greek round-trip cleanly; complex LaTeX (stacked fractions, matrices, large operators) can lose fidelity on Google's import and may need a touch-up.
- Kept standalone (not folded into `copy`) on purpose: it writes to Google Drive over the network with external dependencies — a different contract from `copy`'s instant, offline, clipboard-only commands.

## copy v2.3.0 (2026-05-04)

`/copy:slack` now produces a **native Slack table** on paste when the resolved content is just a table.

### New
- **Native Slack table paste (table-only path)** — When the content is a bare table, `/copy:slack` puts a Google-Sheets-flavored payload on the macOS pasteboard: `public.utf8-plain-text` carries TSV, and `public.html` carries a `<table>` wrapped with `<google-sheets-html-origin>` and `data-sheets-root="1"`. Slack's composer recognizes that exact shape and converts the paste into a real native table block — same render as a bot posting via the Block Kit `table` API.
- New `## Native Table Paste` section in `commands/slack.md` with the full TSV + HTML + JXA `NSPasteboard` recipe (plain `pbcopy` is not enough for this path).

### Changed
- **Router** (`/copy slack`): step 4 of the workflow now branches Slack into table-only (JXA path) vs mixed/prose (`pbcopy`); the destination rules and the example explicitly call out the same branch so a model following either prompt can't fall back to plain text and silently break native rendering.
- Mixed/prose Slack guidance (bold, links, QuickChart) is now scoped to the mixed path. Adding any prose or chart URL to the table-only path would convert the paste into mixed content and Slack would drop the native render — the docs spell this out.

### Why "table-only"?
Slack's composer recognizes the Sheets-flavored clipboard only when the paste is a table. Add prose around the table and Slack falls back to plain text. For prose + native table together, the realistic options are:
- Two pastes (prose first, table-only second), or
- Use a Slack MCP / webhook that posts via `chat.postMessage` with a Block Kit `table` block.

End users still cannot construct a native table block in the composer manually — that's a Slack platform constraint, not a plugin gap.

## x v2.0.0 (2026-04-29)

**Breaking change:** plugin renamed `tweet` → `x`. Command `/tweet` is now `/x:tweet`. Update any scripts or muscle memory.

### New
- **`/x:read`** — Fetch a tweet by URL or ID via X API v2 (`GET /2/tweets/:id`) and load it into the conversation as markdown (author, timestamp, public metrics, replied-to / quoted tweets, media). Reuses `/x:tweet` Keychain credentials. Metered by X at ~$0.005 / post read.
- Plugin description updated to cover both posting and reading.

### Changed
- Plugin directory `plugins/tweet/` → `plugins/x/`.
- `plugins/x/.claude-plugin/plugin.json` `name` field is now `x`.
- `marketplace.json` plugin entry renamed and now lists both `./skills/tweet` and `./skills/read`.

### Migration

**If you had the old `tweet` plugin installed**, Claude Code's plugin cache still points at `plugins/tweet/` and `/plugin update` will fail with `Plugin source not found at .../plugins/tweet`. The directory and entry name both moved, so this is a fresh install, not an upgrade.

To migrate:
1. `/plugin` → select `tweet` → **Uninstall**
2. `/plugin` → install `x` from this marketplace
3. Restart Claude Code so the new commands register

Keychain credentials live under service `x-api` and are untouched — `/x:tweet` will pick them up immediately. Just update muscle memory: `/tweet` → `/x:tweet`, and you get `/x:read` for free.

## tweet v1.3.0 (2026-03-30)

Voice learning and skill structure improvements.

### New
- **Voice learning**: Reads `LEARNINGS.json` before drafting to match your established voice, appends observations after each posted tweet
- `config.json` for operational defaults (char target, thread style)
- `references/` directory with extracted char-counting rules and drafting guidelines

### Changed
- Scoped `allowed-tools` to `Bash(python3*), Bash(bash scripts/*)` for security
- Expanded description with negative trigger cases
- Trimmed SKILL.md from 134 to 92 lines via progressive disclosure
- Removed duplicate credential setup and verbose script output sections

## copy v2.2.2 (2026-04-29)

Bugfix: `/copy:slack` now emits Markdown `[text](url)` links instead of Slack's `<url|text>` Block Kit syntax.

### Fixed
- **Slack**: Links use Markdown `[text](url)` — renders as a hyperlink in the composer when "Format messages with markup" is enabled in Slack preferences. The previous `<url|text>` form is API/`mrkdwn` syntax and renders literally in the composer. Raw URLs remain a safe fallback (Slack auto-unfurls them). (#6)
- Router (`/copy slack`) updated to match.

## copy v2.2.1 (2026-04-05)

Bugfix: resolve format inconsistencies between router and subcommands.

### Fixed
- **Jira**: Router had stale wiki markup (`||header||`, `*bold*`); now matches `jira.md` Markdown syntax
- **Gmail**: `gmail.md` incorrectly used `pbcopy`; now uses `textutil` → RTF → `osascript` for rich text paste
- **Router**: Added `richformat` and `cleartext` to argument list, examples, and clipboard rules
- **Router**: Renamed `/copy email` → `/copy gmail` for consistency with actual command name

## copy v2.2.0 (2026-03-30)

### New
- `/copy:md` - Copy as standard Markdown (tables, headers, bold, links, code blocks)

---

## v2.0.0 (2025-12-29)

**Breaking Change:** Restructured `/copy` command into separate format-specific commands.

### New Commands
- `/copy:slack` - Format for Slack
- `/copy:gchat` - Format for Google Chat
- `/copy:gmail` - Format for Gmail/email (HTML)
- `/copy:gdocs` - Format for Google Docs (Markdown)
- `/copy:jira` - Format for Jira Cloud (Markdown)
- `/copy:cleartext` - Plain text
- `/copy:richformat` - Rich Text Format (RTF)

### Changes
- Plugin renamed from `copy-command` to `copy` for cleaner namespacing
- Each format is now a separate command (`/copy:slack` instead of `/copy slack`)
- Jira format updated to use Markdown (Jira Cloud) instead of wiki markup
- All commands accept optional `[what to copy]` argument

### Migration
Old: `/copy slack the table`
New: `/copy:slack the table`

---

## v1.x (2025-12-29)

Initial releases with single `/copy` command and various structural experiments.

- v1.3.0 - Skills-based structure attempt
- v1.2.0 - GitHub sync fixes
- v1.0.0 - Initial plugin release
