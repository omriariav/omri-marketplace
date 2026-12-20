---
name: read
description: |
  Read one X (Twitter) post by URL or id (optionally with the author's thread) into the conversation.
  Use for "/x:read <url>", "what does this tweet say", or a pasted x.com / twitter.com status link the user wants to discuss, summarize or reply to.
  NOT for timelines, search, profiles or bookmarks (use their skills) and NOT for posting (use post).
argument-hint: '<x.com URL or numeric post id> [--thread] [--json]'
allowed-tools: Bash(xcli read:*), Bash(xcli cache stats), Bash(xcli cache stats:*), Bash(xcli help:*), Read
user-invocable: false
---

# Read - one post

Shared rules, exit codes and cost: `../../references/xcli.md`. If `xcli` is missing or exits 4, follow `../setup/SKILL.md`.

1. Take the URL or id from `$ARGUMENTS` as one argument; pass flags separately.
2. Run `xcli read <post>`. Add `--thread` when the user wants the whole thread (the author's own posts in the conversation; this uses recent search, so it covers only the last 7 days - tell the user if the thread looks cut off). Add `--json` only when the user asks for raw data.
3. Show the markdown as printed, or summarize it if that is what was asked.
4. To reply or quote, hand off to the `post` skill with the post id (`--reply-to` / `--quote`).

## Long-form articles

When the post is an X article (body is a link to `x.com/i/article/...`), the API exposes only the title. `xcli read` prints the title, the article URL and a note saying so. If the user needs the body, hand off to a browser tool to open the article URL; do not guess its content.

## Errors

Exit 5 with 404: the post was deleted, is private, or the id is wrong - do not retry. Everything else: see the shared table.

One `read` costs about one post read plus one user read; `--thread` adds the thread's posts.

## Cached copies (xcli v0.2.0 or newer)

`xcli read` keeps the posts it fetches in a local cache for 7 days. A later `read` of the same post is answered from the cache with no request and no charge. `bookmarks`, `timeline`, `mentions`, `likes` and `search` store the posts they list too; a listed post is served to `read` when it is plain (no reply, quote, repost or media), and any other is fetched once by `read` and cached after that. An older xcli has no cache and always calls the API.

- A cached copy ends with the line `_Cached copy fetched <time>; metrics are as of then. Pass --no-cache for a fresh read._` (with `--json`: `"cached": true` and `"fetched_at"`). When you show or summarize the post, keep that fact: say when the copy was fetched if you quote likes, reposts, replies or views.
- Run `xcli read <post> --no-cache` only when freshness matters: the user asks for the current numbers, says the post was edited or deleted, or the copy is too old for the decision at hand. It calls the API and is billed. Do not add `--no-cache` by default.
- The `--thread` search is always live, also when the post itself came from the cache.
- `xcli cache stats` (local, no network) shows how many posts are cached and an estimate of what the cache saved. `xcli cache clear` empties it; it is not pre-approved here, so Claude Code asks first. Run it only when the user asks, or after they switch X accounts.
