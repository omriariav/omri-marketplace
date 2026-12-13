---
name: timeline
description: |
  Show X posts as a feed: the user's home timeline, one user's posts, their mentions, or their likes. Read-only.
  Use for "/x:timeline", "what's on my timeline", "what did @user post", "my mentions", "what did I like".
  NOT for keyword search (use search), a single post (use read), or bookmarks (use bookmarks).
argument-hint: '[--user REF] [--mentions] [--likes] [--limit N]'
allowed-tools: Bash(xcli timeline), Bash(xcli timeline:*), Bash(xcli mentions), Bash(xcli mentions:*), Bash(xcli likes), Bash(xcli likes:*), Bash(xcli balance), Bash(xcli balance:*), Bash(xcli help:*), Read
user-invocable: false
---

# Timeline (read-only)

Shared rules, exit codes and cost: `../../references/xcli.md`. Each post shown is billed, so keep `--limit` at 10-20 unless asked for more.

| Want | Command |
|---|---|
| Home timeline | `xcli timeline --limit N` |
| A user's posts | `xcli timeline --user @handle --limit N` (`--exclude replies,retweets` to drop them) |
| Only newer than a post | add `--since-id ID` |
| Mentions of the user | `xcli mentions --limit N` |
| Posts a user liked | `xcli likes --user REF --limit N` (default: the authenticated user) |

Present the markdown as printed or summarize it. To answer or quote one of the posts, hand off to the `post` skill with its id. To go deeper on one post, use `read`.
