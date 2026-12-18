---
name: search
description: |
  Search X posts by keyword or operators: recent search (last 7 days) or full archive. Read-only.
  Use for "/x:search <query>", "what are people saying about ...", "find tweets from @user about ...".
  NOT for a user's feed (use timeline), a known post (use read), or post-count analytics (use api).
argument-hint: '<query> [--limit N] [--archive] [--since ISO] [--until ISO]'
allowed-tools: Bash(xcli search:*), Bash(xcli balance), Bash(xcli balance:*), Bash(xcli help:*), Read
user-invocable: false
---

# Search (read-only)

Shared rules, exit codes and cost: `../../references/xcli.md`.

`xcli search "<query>" --limit N` searches the last 7 days. Add `--archive` for the full archive (older posts; may need a higher API tier and costs more - say so before using it), `--sort relevancy` for ranking instead of recency, `--since` / `--until` (ISO 8601) to bound the time.

Query operators (combine with spaces = AND, `OR`, `-` to exclude, parentheses to group): `from:user`, `to:user`, `@user`, `#tag`, `"exact phrase"`, `is:reply`, `-is:retweet`, `has:media`, `has:links`, `lang:en`, `conversation_id:ID`, `url:"example.com"`. Quote the query for the shell. Run `xcli search --help` for the exact flags.

Cost: every returned post is billed. The default `--limit` is 10 (the API returns at least 10 per page); refine the query instead of raising the limit, and never run many searches in a loop. Summarize the results for the user; to read one in full use `read`.
