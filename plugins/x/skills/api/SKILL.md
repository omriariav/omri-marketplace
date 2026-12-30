---
name: api
description: |
  Reach any X API v2 operation (276 of them) that the other /x skills do not cover: lists, spaces, communities, trends, usage, media, compliance, webhooks, streams, community notes, articles, news, activity, account activity, connections and more.
  Use for "/x:api", "what can the X API do", "create a list", "get trends for ...", "check my API usage", or any X task no other /x skill names.
  NOT for plain post/read/search/DM/engage tasks (use those skills).
argument-hint: '<what you want to do on X>'
allowed-tools: Bash(xcli ops), Bash(xcli ops:*), Bash(xcli describe:*), Bash(xcli auth check:*), Bash(xcli auth status), Bash(xcli auth status:*), Bash(xcli preview:*), Bash(xcli balance), Bash(xcli balance:*), Bash(xcli help:*), Read, AskUserQuestion
user-invocable: false
---

# API - every other operation

Shared rules, including the `--yes` approval rule and exit codes: `../../references/xcli.md`. If `xcli` is missing or exits 4, follow `../setup/SKILL.md`.

## Workflow

1. **Find** the operation.
   - `xcli ops --search <word>` (matches id, path, summary and description), e.g. `--search list`, `--search trend`.
   - `xcli ops --group <group>` lists one group. Groups: `account`, `account-activity`, `activity`, `articles`, `bots`, `broadcasts`, `calls`, `chat`, `communities`, `community-notes`, `compliance`, `connections`, `direct-messages`, `general`, `lists`, `media`, `news`, `posts`, `spaces`, `stream`, `trends`, `usage`, `users`, `webhooks`.
   - `--read-only` or `--mutating` narrows to GET vs everything else; `--scheme oauth1|oauth2|bearer|none` narrows to one scheme (`xcli auth check` is authoritative for what the user can run now).
2. **Read** it: `xcli describe <operation>` shows parameters, body schema, auth schemes, OAuth 2.0 scopes, pagination and an example. Then run `xcli auth check <operation>` (no network): it says whether the operation can run with the stored credentials and, if not, the one command that fixes it. Tell the user that command; do not compose one yourself.
3. **Preview**: `xcli preview call <operationId> [flags]` (or `xcli preview <group> <command> ...`, `xcli preview api <METHOD> <path> ...`) prints the request and sends nothing. Operations run as `xcli <group> <command> [flags]` or `xcli call <operationId> [flags]`; path and query parameters are flags (`--max-results 10`) or `-p name=value`; `xcli describe <operationId>` lists them; bodies use `--body '{...}'`, `--body @file` or `--set dotted.path=value`; `me` and `@handle` are accepted for user ids. The raw form is `xcli api <METHOD> <path>` for anything not in the spec.
4. **Run**.
   - **GET (read-only)**: run it. Only discovery (`ops`, `describe`, `auth check`) and `preview` are pre-approved, so Claude Code may prompt for a `call`, a generated command or `xcli api GET`; that is expected. Mind the cost: reads are billed per resource, so use `--limit N` (stops after N items, following pages as needed); `--all` with `--max-pages` follows every page - do not use it unless asked. Raw `xcli api GET <path>` accepts `--output FILE`. Generated binary operations and their `xcli call` form require an output destination. Get approval for the path first and follow the [download rules](../../references/xcli.md#downloads). Streaming operations take `--max-events N` and `--duration SECONDS`; always set one.
   - **Anything else (POST, PUT, DELETE, ...)**: this changes data. Show the user the `xcli preview` output (method, URL, body), say in one line what it will do, and `AskUserQuestion` with that line and the method, URL and body repeated in the question text. Never rely on option previews; if the user answers with free text, follow what it says (see the approval question in the shared reference). Only after approval run the same command without `preview` and with `--yes`. If the request changes, preview it and ask again. Put JSON bodies in a file (`--body @file`, written with the Write tool, which may prompt for permission; that is expected), not inline. When the preview of a create-post request (`createPosts`, `xcli api POST /2/tweets`) has a `cost_hint` (xcli v0.1.4 or newer), a link is in the text: say so and the measured price in the approval question, and offer to post without the link.
5. Present the JSON result briefly; extract what the user asked for rather than dumping it.

Operations that delete data, spend money, or affect other people (deleting lists, webhooks, compliance jobs, blocking, DMs, posting) deserve a plain statement of the effect in the approval question.
