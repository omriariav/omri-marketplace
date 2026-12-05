---
name: engage
description: |
  Like, repost, bookmark, follow, mute, block or hide a reply on X, and undo each. Changes data, so it asks first.
  Use for "/x:engage", "like this tweet", "follow @user", "mute @user", "bookmark this", "hide that reply".
  NOT for posting or replying (use tweet) or DMs (use dm).
argument-hint: '<action> <post url|id | @handle>'
allowed-tools: Bash(xcli:*), Read, AskUserQuestion
user-invocable: false
---

# Engage - one-call actions

Shared rules, including the `--yes` approval rule: `../../references/xcli.md`.

| Action | Undo | Target |
|---|---|---|
| `xcli like` | `unlike` | post |
| `xcli repost` | `unrepost` | post |
| `xcli bookmark` (OAuth 2.0 only) | `unbookmark` | post |
| `xcli hide-reply` | `unhide-reply` | a reply to the user's own post |
| `xcli follow` | `unfollow` | user |
| `xcli mute` | `unmute` | user |
| `xcli block` | `unblock` | user |

Workflow:
1. Resolve the target the user means (URL, id, `@handle`). If it is ambiguous, ask.
2. Run `xcli <action> <target>` without `--yes`. It prints the request preview and exits 3.
3. Tell the user in one line what will happen and to whom, then `AskUserQuestion` ("Do it" / "Cancel"). Block and mute are visible in effect, and block also removes follows in both directions: say so.
4. On approval, re-run the identical command with `--yes`. Report the result in one line.

Several targets: list them all in one `AskUserQuestion` and run one command per target after approval. `bookmark` / `unbookmark` need the OAuth 2.0 login; without it they exit 4 and the error prints a `fix` command (also shown by `xcli auth check createUsersBookmark`; typically `xcli auth login --for bookmarks ...`). Relay that command to the user, do not compose one; see `../setup/SKILL.md`.
