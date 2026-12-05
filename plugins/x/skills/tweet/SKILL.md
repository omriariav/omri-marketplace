---
name: tweet
description: |
  Draft, preview and post to X (Twitter): single posts, threads, replies, quotes, media, and deleting your own post. Always asks approval first and learns the user's voice.
  Use for "/x:tweet", "tweet this", "post a thread", "reply to this tweet", "delete that tweet".
  NOT for reading (use read), likes/reposts/follows (use engage), or DMs (use dm).
argument-hint: '<text or topic to post> [--reply-to <url|id>]'
allowed-tools: Bash(xcli:*), Read, Write, AskUserQuestion
user-invocable: false
---

# Tweet - draft, approve, post

Shared rules (the `--yes` approval rule, exit codes, text via files): `../../references/xcli.md`. If `xcli` is missing or exits 4, follow `../setup/SKILL.md`. Posting works with OAuth 1.0a or OAuth 2.0 credentials.

Before drafting, read `references/drafting-guidelines.md`, `config.json`, and `LEARNINGS.local.json` in this directory. `LEARNINGS.json` is a shipped template only: never read it for voice and never put real preferences in it.

## Workflow

1. **Draft.** Use `$ARGUMENTS` as is if it is clear post text; if it is a topic, draft the text in the user's voice. For a reply or quote, run the `read` skill on the target first so the draft fits it.
2. **Count.** Write the text to a temp file (Write tool), then `xcli count --from-file PATH`. It prints `weighted_length`, `limit`, `remaining` and `valid` (plus `invalid_characters` if X rejects some character) using X's real counting (every URL is 23, emoji 2, CJK 2), so trust it and do not estimate by hand. Use it before every preview.
3. **Preview, then ask.** Show the **full text** in a quote block with `(N/280)`, plus the mode (new post, reply to X, quote of Y, media files, alt text). Then `AskUserQuestion`:
   - Within 280: "Post it" / "Edit" / "Cancel".
   - Over 280: "Post as thread" / "Shorten it" / "Cancel". (`--long` posts one long post (X Premium accounts only); `post --thread` auto-splits into numbered parts, but prefer your own split.)
4. **Thread preview.** Split at natural paragraph or idea boundaries, not at a character count. Show every part in full with its own count (`1/3: ... (278/280)`), counting each part with `xcli count`. Write all parts to one file, separated by a line containing only `---`. Ask again: "Post it" / "Edit" / "Cancel".
5. **Post, only after approval.** Every command takes the text from a file.
   - Single: `xcli post --from-file PATH --yes`
   - Reply / quote: add `--reply-to <post>` / `--quote <post>`
   - Media: add `--media PATH` (repeatable); `--alt TEXT` (repeatable) gives the alt text of the `--media` file in the same position. The upload and the post happen in one call, after one approval. `--media-id ID` attaches media uploaded earlier with `xcli upload`.
   - Who can reply: `--reply-settings following|mentionedUsers|subscribers|verified`; into a community: `--community ID`.
   - Thread: `xcli thread --from-file PARTS --yes` (add `--reply-to <post>` to continue under an existing post). It validates every part before sending anything.
   Before step 3 or 4's question, you can run the same command with `--dry-run`: it prints every request that would be sent (each upload step and each thread part) and sends nothing. Without `--yes` the command exits 3 with the same previews in a `requests` array. The user's approval covers the exact text and flags shown, so change nothing afterwards without asking again.
6. **Confirm.** Print the URL(s) from the JSON output (`url`; threads return an array with `part`). If a thread fails midway, the error lists the parts already published (ids and URLs) and, for `thread`, the unposted ones: report them and ask before deleting or continuing (`--reply-to` the last published part).
7. **Learn.** Append observations to `LEARNINGS.local.json` (see below).

## Delete

`xcli delete <post>` only removes your own posts. Show the post (`xcli read`), ask with `AskUserQuestion`, then run again with `--yes`. Use it to undo a mistaken post. Output: `{"deleted": true, ...}`.

## Voice learning

If `LEARNINGS.local.json` does not exist, create it with the Write tool containing `{"entries": []}`. After a post succeeds, append entries for patterns you noticed (tone changes the user made while editing, words they added or removed, structure preferences, explicit style feedback). Each entry: `date`, `category` (`tone`, `phrasing`, `structure` or `feedback`), `observation`. Skip duplicates. Above 30 entries, consolidate before appending. Never edit the tracked `LEARNINGS.json`.

## Rules

- Never post without approval through `AskUserQuestion`, and never ask "Post it?" without showing exactly what will be posted.
- The text that was counted, previewed and approved is the text that is posted: the same file, unchanged.
- Never build post text inline in a shell command.
