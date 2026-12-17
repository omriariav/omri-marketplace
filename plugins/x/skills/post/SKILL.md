---
name: post
description: |
  Draft, preview and post to X (Twitter): single posts, threads, replies, quotes, media, and deleting your own post. Always asks approval first and learns the user's voice.
  Use for "/x:post", "post to X", "tweet this", "post a thread", "reply to this tweet", "delete that tweet".
  NOT for reading (use read), likes/reposts/follows (use engage), or DMs (use dm).
argument-hint: '<text or topic to post> [--reply-to <url|id>]'
allowed-tools: Bash(xcli count:*), Bash(xcli read:*), Bash(xcli preview:*), Bash(xcli whoami), Bash(xcli whoami:*), Bash(xcli balance), Bash(xcli balance:*), Bash(xcli help:*), Read, AskUserQuestion
user-invocable: false
---

# Post - draft, approve, post

Shared rules (the `--yes` approval rule, exit codes, text via files): `../../references/xcli.md`. If `xcli` is missing or exits 4, follow `../setup/SKILL.md`. Posting works with OAuth 1.0a or OAuth 2.0 credentials.

Before drafting, locate the learned-voice file `LEARNINGS.local.json`. Take the first of these that applies:
1. The instruction that launched this skill (for example the `/x:post` command) named the plugin data directory as a real path: use `<that directory>/LEARNINGS.local.json`.
2. This path is a real directory, not the literal variable name: `${CLAUDE_PLUGIN_DATA}` (Claude Code fills it in only when it loads this skill directly). Use `<that directory>/LEARNINGS.local.json`.
3. Otherwise (other agents, no data directory known): use `LEARNINGS.local.json` next to this `SKILL.md`, and tell the user once that this location does not survive a plugin update.

Never take the directory from the shell environment variable `CLAUDE_PLUGIN_DATA` and never expand it in a shell command: in a shell it may point to another plugin's data folder.
- If the file is missing at that location, look for an old copy at `skills/post/` or `skills/tweet/` under the plugin root (two directories above this `SKILL.md`) and in sibling version directories next to the plugin root (the previous plugin versions). If you find one, copy its content to the new location and tell the user in one line. If none exists, create it with `{"entries": []}`.
- File writes follow the user's permission mode and may prompt; that is expected.
Then read `references/drafting-guidelines.md` and `LEARNINGS.local.json`. `LEARNINGS.json` (next to this file) is a shipped template only: never read it for voice and never put real preferences in it.

## Workflow

1. **Draft.** Use `$ARGUMENTS` as is if it is clear post text; if it is a topic, draft the text in the user's voice. For a reply or quote, run the `read` skill on the target first so the draft fits it. For a thread, split at natural paragraph or idea boundaries, not at a character count.
2. **Write to a file.** Put the text in a temp file with the Write tool (it may prompt for permission, which is expected; a thread: all parts in one file, separated by a line containing only `---`). Every command below takes its text from that file.
3. **Count.** `xcli count --from-file PATH` prints `weighted_length`, `limit`, `remaining` and `valid` (plus `invalid_characters` if X rejects some character) using X's real counting (every URL is 23, emoji 2, CJK 2); trust it and do not estimate by hand. For a thread, count each part (one file per part, or one call per part). Fix anything invalid or over 280 first: shorten, or split into a thread (`--long` posts one long post, X Premium accounts only; `post --thread` auto-splits, but prefer your own split).
4. **Preview the exact command** (and confirm which account will post with `xcli whoami`) with `xcli preview <command>`. It prints every request that would be sent (each upload step and each thread part) in a `requests` array and sends nothing. The preview is mandatory: always for `--media`, `thread`, `--reply-to`, `--quote`, `--community` and `--long`, and by default for plain posts too. Commands:
   - Single: `xcli preview post --from-file PATH`
   - Reply / quote: add `--reply-to <post>` / `--quote <post>` (flags below go after `xcli preview post`)
   - Media: add `--media PATH` (repeatable); `--alt TEXT` (repeatable) is the alt text of the `--media` file in the same position. Upload and post are one call, one approval. `--media-id ID` attaches media uploaded earlier with `xcli upload PATH`, which is also a write: preview it the same way first (`xcli preview upload PATH`).
   - Who can reply: `--reply-settings following|mentionedUsers|subscribers|verified`; into a community: `--community ID`.
   - Thread: `xcli preview thread --from-file PARTS` (add `--reply-to <post>` to continue under an existing post). It validates every part before sending anything. For a thread of three or more parts, also run `xcli balance` now.
   - Look in the preview for a `cost_hint` (for a thread or media post, in each of `requests[]`). It is present only when that request's text contains a link (xcli v0.1.4 or newer) and carries `links` and `measured_usd`. A plain post has no `cost_hint`.
5. **Show and ask.** In the chat message right before the question, show the **full text** in a quote block with `(N/280)` (a thread: every part in full with its own count, `1/3: ... (278/280)`), the mode (new post, reply to X, quote of Y, media files, alt text) and the preview from step 4. Writes are billed: for a thread, give the likely total (measured prices in the shared cost rules), and for three or more parts give the current balance. If the preview has a `cost_hint`, say which post (a thread: which part) carries a link and the measured price from the hint (`measured_usd`, against `baseline_usd` for plain text). With an older xcli that prints no `cost_hint`, notice links yourself and say that the link is the expensive part. Then `AskUserQuestion`: "Post it" / "Edit" / "Cancel", with the text repeated in the question itself (a long thread: the part count and the first line of each part). When there is a `cost_hint`, add one more option, "Post without the link" (several links: "Post without the links"; a thread: name the part or parts, for example "Post without the link in part 2"). Never rely on option previews, and if the user answers with free text instead of an option, follow what it says (see the approval question in the shared reference).
   - If the user picks "Post without the link(s)": remove the link(s) listed in `cost_hint.links` from the text, tidy leftover whitespace or a dangling colon, write the file again, and go back to step 3 (count, preview, show and ask). Never send the edited text without a fresh approval. If removing the link leaves the text empty or pointless (the post is only a link, or the text refers to it, like "read it here:"), say so and treat the choice as "Edit" instead of posting a broken sentence. Do not suggest moving the link into a reply to save money: nothing measured so far shows that a reply with a link costs less.
6. **Only on approval, run the same command without `preview` and with `--yes` added** (for example `xcli post --from-file PATH --yes`). Claude Code will then show its own permission prompt for it (it may come from the plugin's hook and carry its reason); that is expected, and the hard stop. Do not work around it (see the shared reference). The file content must not change between the preview and this run: if the text changes, the approval is void; go back to step 3.
7. **Report.** Print the URL(s) from the JSON output (`url`; threads return an array with `part`). After a thread of three or more parts, run `xcli balance` and report the balance and the difference. If a thread fails midway, the error lists the parts already published (ids and URLs) and, for `thread`, the unposted ones: report them and ask before deleting or continuing (`--reply-to` the last published part).
8. **Learn.** Append observations to `LEARNINGS.local.json` (see below).

## Delete

`xcli delete <post>` only removes your own posts. Show the post (`xcli read`), run `xcli preview delete <post>`, ask with `AskUserQuestion`, then run `xcli delete <post> --yes`. One approval covers one post id. Use it to undo a mistaken post. Output: `{"deleted": true, ...}`.

## Voice learning

After a post succeeds, append entries for patterns you noticed (tone changes the user made while editing, words they added or removed, structure preferences, explicit style feedback). Each entry: `date`, `category` (`tone`, `phrasing`, `structure` or `feedback`), `observation`. Skip duplicates. Above 30 entries, consolidate before appending. Never edit the tracked `LEARNINGS.json`.

## Rules

- Never post without approval through `AskUserQuestion`, and never ask "Post it?" without showing exactly what will be posted.
- The text that was counted, previewed and approved is the text that is posted: the same file, unchanged.
- Never build post text inline in a shell command.
