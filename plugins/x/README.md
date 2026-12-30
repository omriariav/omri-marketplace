# X for AI agents

Use [xcli](https://github.com/omriariav/xcli) with your own X API credentials. This unofficial plugin is independent of X Corp. Follow the [marketplace installation instructions](../../README.md#installation) for your agent, then [set up xcli](skills/setup/SKILL.md).

## Read a post, replies and quotes

Give the agent a post URL or id and ask “Who quoted this?” or “Which replies should I answer?” In Claude Code you can also run these commands.

```text
/x:read 20 --replies
/x:read 20 --quotes
/x:read 20 --thread --replies --quotes --limit 10
```

- `--thread` shows the author's own posts from the last 7 days in this conversation.
- `--replies` shows other people's replies from the last 7 days, including nested replies. If the target is itself a reply, you get only direct replies to it.
- `--quotes` shows posts quoting that exact post without the 7-day cutoff.

`--replies` and `--quotes` need xcli v0.4.0 or newer. Older versions such as v0.2.0 already accept `--limit` with `--thread`. If xcli reports an unknown flag, update with `go install github.com/omriariav/xcli/cmd/xcli@latest` and check `xcli version`.

Each requested list is live, even when the original post comes from cache. The default limit is 20 per list (1–1,000). Each page asks for at least 10 posts. X bills for returned posts and users, so a small display limit can still cost more than the visible results suggest. See [read costs](references/xcli.md#cost).

The [read skill](skills/read/SKILL.md) points out incomplete lists. With `--json`, check `replies.meta.more` and `quotes.meta.more` independently and keep warnings and coverage notices. You can ask for a shortlist of questions or feedback worth answering. Reading never sends an answer. The [post skill](skills/post/SKILL.md) previews each response for separate approval.
