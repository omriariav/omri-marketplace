# xcli - shared reference for every /x skill

The skills in this plugin hold no API logic. They decide what to do and when to ask the user; the `xcli` binary talks to X. Run `xcli --help`, `xcli <command> --help` and `xcli describe <operation>` for flags - this file only holds what every skill shares.

## Locate the binary

`xcli` must be on PATH (`command -v xcli`). If it is missing, or a command fails with exit code 4, follow `../skills/setup/SKILL.md`.

## Safety rule: `--yes` is the user's approval

`xcli` refuses any request that changes data (every method except GET: posting, deleting, liking, following, DMs, list edits, ...) unless `--yes` is passed. Without it, it prints a preview of the request and exits 3.

- Run the command first **without** `--yes` (or with `--dry-run`, which does no network I/O) and show the user what will be sent.
- Ask with `AskUserQuestion`. Add `--yes` only after the user approves that exact action. A different target, text or flag needs a new approval.
- Never add `--yes` on the first run, never pass it "to save a step", and never put it in a loop over many targets without approval of the whole list.

Read-only skills (`read`, `timeline`, `search`, `user`, `bookmarks`) never need `--yes`.

## Output and errors

- Curated commands print markdown; add `--json` for the raw payload. Generic operations always print JSON.
- Errors go to stderr as one line of JSON: `{"error": "...", "kind": "...", ...}`. The exit code says what failed:

| Exit | Kind | What to do |
|---|---|---|
| 1 | error | Read the message; do not retry blindly. |
| 2 | usage | Fix the command (`xcli <command> --help`). |
| 3 | confirmation_required | Expected on a write without `--yes`: show the preview, ask the user. |
| 4 | auth | The error's `fix` field holds the exact command; tell the user that command (`xcli auth check <operation>` shows it without network). See `../skills/setup/SKILL.md`. |
| 5 | api | Show the API's title/detail. 403 = no access or wrong tier; 404 = deleted, private or wrong id. Do not retry. |
| 6 | rate_limit | Tell the user when the limit resets (`reset_at` / `retry_after` in the error). Do not loop; `--wait` retries once after the reset. |
| 7 | network | Offer one retry. |

## Cost

X bills reads per resource: about $0.005 per post and $0.010 per user read. Keep `--limit` small (default to 10-20), never loop over many reads, and never fetch more than the user asked for. Writes are cheap but rate-limited.

## References and ids

Post arguments accept an x.com / twitter.com status URL or a numeric id. User arguments accept `me`, `@handle`, `handle` or a numeric id.

## Passing text

Text that goes into a post or DM travels through a file (write it with the Write tool, then `--from-file PATH`), never inline in the shell. Apostrophes, quotes, newlines and non-ASCII then arrive exactly as written.
