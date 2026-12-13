# xcli - shared reference for every /x skill

The skills in this plugin hold no API logic. They decide what to do and when to ask the user; the `xcli` binary talks to X. Run `xcli help <command>` and `xcli describe <operation>` for flags - this file only holds what every skill shares.

## Locate the binary

`xcli` must be on PATH (`command -v xcli`). If it is missing, or a command fails with exit code 4, follow `../skills/setup/SKILL.md`.

## Safety rule: `--yes` is the user's approval

`xcli` refuses any request that changes data (every method except GET, and the curated write commands `post`, `thread`, `delete`, `upload`, `like`/`unlike`, `repost`/`unrepost`, `bookmark`/`unbookmark`, `follow`/`unfollow`, `mute`/`unmute`, `block`/`unblock`, `hide-reply`/`unhide-reply`, `dm send`, and `auth logout`) unless `--yes` is passed. Without it, it prints the request and exits 3.

- **Workflow for every write:** `xcli preview <the exact command>` -> show the user what will be sent -> `AskUserQuestion` -> on approval run the real command with `--yes`. `xcli preview` prints what the command would send (same JSON as `--dry-run`, a `requests` array for multi-request commands), exits 0, and can never send or write anything; it rejects `--yes`. The previewed command and the sent command are identical except for the word `preview` and the added `--yes`.
- Skills pre-approve only read and preview commands, so Claude Code shows its own permission prompt for the real write. That prompt is expected and is the hard stop: never work around it (no env-variable prefixes, no absolute path to the binary, no `sh -c` wrapping, no asking the user to allow `xcli` broadly). Always invoke plain `xcli ...`. Generated group commands such as `xcli users ...` are never pre-approved (the patterns match whole command words); they always go through preview and the prompt. These allow rules are a convenience, not a security boundary: `xcli`'s refusal to write without `--yes` and the user's approval are the actual controls. If the user has allowed `xcli` broadly in their own settings or runs in a bypass mode, no prompt appears; then your question plus `--yes` are the only gates, so never skip the question.
- A user reference that was not looked up appears in a preview as a placeholder such as `{id of @x}` or `{id of me}`, with a `warnings` entry (also `xcli: warning:` on stderr) naming the lookup that runs when the command really sends. That is expected, not an error: show the user the handle they are approving. Numeric ids and cached identities show the real id.
- Add `--yes` only after the user approves that exact action. A different target, text or flag needs a new approval and a new preview.
- A failed or interrupted write is never re-run on your own. After a network error or timeout the request may already have been applied: check the state first (`xcli read`, `xcli timeline --user me`, or the relevant list), tell the user what you found, and re-run only after a fresh approval.
- Never add `--yes` on the first run, never pass it "to save a step", and never put it in a loop over many targets without approval of the whole list.

Read-only skills (`read`, `timeline`, `search`, `user`, `bookmarks`) never need `--yes`.

## Output and errors

- Curated commands print markdown; add `--json` for the raw payload. Generic operations always print JSON.
- Errors go to stderr as one line of JSON: `{"error": "...", "kind": "...", ...}`. The exit code says what failed:

| Exit | Kind | What to do |
|---|---|---|
| 1 | error | Read the message; do not retry blindly. |
| 2 | usage | Fix the command (`xcli help <command>`). |
| 3 | confirmation_required | A write was run without `--yes`: use `xcli preview` for the preview, ask the user. |
| 4 | auth | The error's `fix` field holds the exact command; tell the user that command (`xcli auth check <operation>` shows it without network). See `../skills/setup/SKILL.md`. |
| 5 | api | Show the API's title/detail. 403 = no access or wrong tier; 404 = deleted, private or wrong id. Do not retry. |
| 6 | rate_limit | Tell the user when the limit resets (`reset_at` / `retry_after` in the error). Do not loop; `--wait` retries once after the reset. |
| 7 | network | A read may be retried once. A write may already have been applied: never re-run it without checking state and a fresh approval (see the safety rule). |

## Cost

X bills reads per resource: about $0.005 per post and $0.010 per user read. Keep `--limit` small (default to 10-20), never loop over many reads, and never fetch more than the user asked for. Writes are cheap but rate-limited.

## References and ids

Post arguments accept an x.com / twitter.com status URL or a numeric id. User arguments accept `me`, `@handle`, `handle` or a numeric id.

## Passing text

Text that goes into a post or DM travels through a file (write it with the Write tool, then `--from-file PATH`; the file write may trigger a permission prompt, which is expected and shows the user the exact text), never inline in the shell. Apostrophes, quotes, newlines and non-ASCII then arrive exactly as written.
