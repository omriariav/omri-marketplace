# xcli - shared reference for every /x skill

The skills in this plugin hold no API logic. They decide what to do and when to ask the user; the `xcli` binary talks to X. Run `xcli help <command>` and `xcli describe <operation>` for flags - this file only holds what every skill shares.

## Locate the binary

`xcli` must be on PATH (`command -v xcli`). If it is missing, or a command fails with exit code 4, follow `../skills/setup/SKILL.md`.

## Safety rule: `--yes` is the user's approval

`xcli` refuses any request that changes data (every method except GET, and the curated write commands `post`, `thread`, `delete`, `upload`, `like`/`unlike`, `repost`/`unrepost`, `bookmark`/`unbookmark`, `follow`/`unfollow`, `mute`/`unmute`, `block`/`unblock`, `hide-reply`/`unhide-reply`, `dm send`, and `auth logout`) unless `--yes` is passed. Without it, it prints the request and exits 3.

- **Workflow for every write:** `xcli preview <the exact command>` -> show the user what will be sent -> `AskUserQuestion` -> on approval run the real command with `--yes`. `xcli preview` prints what the command would send (same JSON as `--dry-run`, a `requests` array for multi-request commands), exits 0, and can never send or write anything; it rejects `--yes`. The previewed command and the sent command are identical except for the word `preview` and the added `--yes`.
- **The approval question:** in at least one Claude Code surface `AskUserQuestion` shows only each option's label and description and rejects a `preview` field, so never rely on option previews. Show the full content to be sent in the chat message right before the question, and repeat it inside the question text itself (a long thread: every part in the message; in the question, the part count and the first line of each part). If the user answers with free text instead of an option, follow what it says; it may change the plan (for example "post but don't delete").
- **Always ask for explicit approval of the exact text, target and action**, even if the user's settings allow `xcli` without a permission prompt. If you cannot ask or the answer is unclear, stop. A tool permission prompt cannot replace the approval question.
- Skills pre-approve only reads and previews. Generated group commands such as `xcli users ...` also require preview. Always invoke plain `xcli ...` and respect any permission prompt or denial. Never work around it with environment prefixes, absolute paths or `sh -c`, or ask the user to allow `xcli` broadly.
- For local changes such as `--output FILE`, credential changes or `spec update`, explain the effect and ask for approval first, even when the command takes no `--yes`.
- A user reference that was not looked up appears in a preview as a placeholder such as `{id of @x}` or `{id of me}`, with a `warnings` entry (also `xcli: warning:` on stderr) naming the lookup that runs when the command really sends. That is expected, not an error: show the user the handle they are approving. Numeric ids and cached identities show the real id.
- Add `--yes` only after the user approves that exact action. A different target, text or flag needs a new approval and a new preview.
- A failed or interrupted write is never re-run on your own. After a network error or timeout the request may already have been applied: check the state first (`xcli read`, `xcli timeline --user me`, or the relevant list), tell the user what you found, and re-run only after a fresh approval.
- Never add `--yes` on the first run, never pass it "to save a step", and never put it in a loop over many targets without approval of the whole list.

Read-only skills (`read`, `timeline`, `search`, `user`, `bookmarks`) never need `--yes`.

## Output and errors

- Curated reads normally print Markdown. Add `--json` for the raw payload. Generic operations normally print JSON. Downloads can write response bytes to a file or stdout.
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

## Downloads

Get approval for the exact destination before writing a file. Raw `xcli api` accepts `--output FILE`. Generated binary operations, including their `xcli call` form, require an output destination. Use `--output -` for stdout. Check the exit code before using any result.

With xcli v0.4.0, these rules apply to raw and binary downloads.

- Give the real file path in a writable directory. xcli downloads into a sibling `.xcli-output-*` file and replaces the destination only on success. A failed request leaves an existing regular file intact and creates no new destination file. A killed process can leave the temporary file behind.
- Raw `xcli api` preserves an existing file's permission bits. Ownership can change and other hard links keep the old content. Binary downloads use private files (0600 on Unix), leave `.part` files alone and reject a directory before sending (exit 1).
- Symlinks to regular files, broken symlinks and descriptor paths pointing to regular files fail before sending (exit 2). A directory without write access can also cause exit 2. Pipes and character devices stream directly, including through symlinks. Streams and redirected stdout may contain partial data after failure.
- Final sync or close failures can cause exit 1. Cancellation detected before replacement gives exit 7.

## Cost

X bills reads per resource from a prepaid credit balance; prices vary by endpoint and are not in the API spec. Measured on 2026-12-13: reading 99 bookmarked posts cost $0.10 (about $0.001 per post) looking up 14 users about $0.04, and reading two posts with their expansions $0.03. `xcli balance` shows the remaining balance (read-only, costs nothing, works with the app-only bearer token).

- X's pricing page (docs.x.com/x-api/getting-started/pricing, read 2026-12-20; prices can change) lists $0.005 per post and $0.010 per user returned, and $0.001 per resource for "owned reads": the app owner's own bookmarks, mentions, liked posts and posts. It also says a resource already charged is not charged again in the same UTC day. A repeated live query can still return new billable resources on the same day.
- With xcli v0.2.0 or newer, a cache hit saves the initial `read` lookup. The default lifetime is 7 days. Posts fetched by `read` can be served from cache, as can plain posts (no reply, quote, repost or media) listed by `bookmarks`, `timeline`, `mentions`, `likes` or `search`. A cached copy shows when its metrics were fetched. `xcli read <post> --no-cache` forces a fresh, billed call. `xcli cache stats` (local, free) shows what is cached. See the [read skill](../skills/read/SKILL.md).
- Thread, reply and quote lists are always live, even for cached posts. With v0.4.0+, `xcli read` supports `--replies` and `--quotes`. The same `--limit N` applies to each requested list separately (default 20, range 1–1,000). Each page requests at least 10 posts. Count posts and authors returned by X, including rows xcli omits. At the rates above, 20 posts with 20 distinct authors cost about $0.30 per list before deduplication, plus any initial lookup. `xcli preview` and `--dry-run` show only the initial lookup, so they cannot tell you the total.
- Keep `--limit` small (default to 10-20), never loop over many reads, and never fetch more than the user asked for.
- Before a large read (more than about 100 resources, an archive search, or paging with no limit), say roughly what it will cost and check `xcli balance` first. After one, report the balance difference.
- When the balance is low or 0, say so rather than retrying after a 402/403-style error.
- Writes are billed too. Measured on 2026-12-13 from balance differences (the balance moves in whole cents, so these are approximate): a post containing a link about $0.20; a plain post, each part of a 2-part thread, and a post with an uploaded video about $0.01 each; six engage writes (like, unlike, repost, unrepost, mute, unmute) plus one user lookup $0.07 in total. The link is the expensive part: say so before a post or thread whose parts carry links. With xcli v0.1.4 or newer, `xcli preview` and `--dry-run` add a `cost_hint` to the create-post request (each step of a thread) when the text contains a link; it holds the links found and the measured prices. It is one measurement, not a price list from X, and an older xcli prints no `cost_hint`, so its absence there does not mean the post is cheap. `xcli count` also reports a `links` count from v0.1.4.
- Before a thread or any batch of writes, state the likely total (from the prices above) together with the preview, and report the balance afterwards. Writes are also rate-limited.

## References and ids

Post arguments accept an x.com / twitter.com status URL or a numeric id. User arguments accept `me`, `@handle`, `handle` or a numeric id.

## Passing text

Text that goes into a post or DM travels through a file (write it with the Write tool, then `--from-file PATH`; the file write may trigger a permission prompt, which is expected and shows the user the exact text), never inline in the shell. Apostrophes, quotes, newlines and non-ASCII then arrive exactly as written.
