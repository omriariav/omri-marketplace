---
name: bookmarks
description: |
  List the user's X bookmarks: the latest N, or only what was bookmarked since the last check. Read-only.
  Use for "/x:bookmarks", "my bookmarks", "what's new in my bookmarks", "what did I save on X".
  NOT for adding or removing a bookmark (use engage) or for likes (use timeline).
argument-hint: '[--limit N] [--new] [--peek] [--folder ID]'
allowed-tools: Bash(xcli bookmarks), Bash(xcli bookmarks:*), Bash(xcli balance), Bash(xcli balance:*), Bash(xcli help:*), Read
user-invocable: false
---

# Bookmarks (read-only)

Shared rules, exit codes and cost: `../../references/xcli.md`. Reading works with OAuth 1.0a or OAuth 2.0 credentials; adding or removing bookmarks needs OAuth 2.0 (`engage` skill). An exit 4 means follow `../setup/SKILL.md`.

- Latest N, newest bookmark first: `xcli bookmarks --limit N` (the default is 20; pass a smaller N unless the user wants more).
- Only what is new since the last run: `xcli bookmarks --new`. The first run returns the latest `--limit` and records a baseline; later runs return just the additions.
- Look without consuming: `xcli bookmarks --new --peek` does not move the baseline. Use it when the user only wants to know whether anything is new, or says "don't mark as seen".
- A keyword search across all bookmarks: the API has no bookmark search, so fetch them once (text only) with a high `--limit` and filter locally. That is one paid read of every bookmark: say so and check `xcli balance` first (see the shared cost rules).
- A folder: `xcli bookmarks --folder ID` (returns post ids only, no text or author; use `read` for any you need). `--new` and `--peek` work with `--folder` too: `xcli bookmarks --folder ID --new`. Each folder keeps its own baseline, separate from the main one, so a folder's first `--new` run returns its latest `--limit`. To find a folder id, `xcli users get-users-bookmark-folders --id me` lists the folders; it is a read, and Claude Code asks permission for it because only `xcli bookmarks` is pre-approved here.

With xcli v0.2.0 or newer, the posts a bookmarks listing returns (not `--folder`, which returns ids only) are kept in xcli's local post cache for 7 days. A later `xcli read` of a plain one (no reply, quote, repost or media) is then answered from the cache with no charge; any other post is fetched once by `read` and cached after that. See the `read` skill for the cached-copy line and `--no-cache`.

After `--new` (without `--peek`) the items count as seen, so show all of them to the user in the same turn. Do not re-run `--new` to "check again". Summarize or group the items if asked; do not fetch the linked posts one by one (each read is billed).
