---
name: engage
description: |
  Like, repost, bookmark, follow, mute, block or hide a reply on X, and undo each. Changes data, so it asks first.
  Use for "/x:engage", "like this tweet", "follow @user", "mute @user", "bookmark this", "hide that reply".
  NOT for posting or replying (use post) or DMs (use dm).
argument-hint: '<action> <post url|id | @handle>'
allowed-tools: Bash(xcli preview:*), Bash(xcli whoami), Bash(xcli whoami:*), Bash(xcli read:*), Bash(xcli user:*), Bash(xcli balance), Bash(xcli balance:*), Bash(xcli help:*), Read, AskUserQuestion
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
1. Resolve the target the user means (URL, id, `@handle`) and look it up with `xcli read <post>` or `xcli user <@handle>` so the user sees what they are acting on; `xcli whoami` shows which account will act. If it is ambiguous, ask.
2. Run `xcli preview <action> <target>`. It prints the request and sends nothing.
3. Tell the user in one line what will happen and to whom, then `AskUserQuestion` ("Do it" / "Cancel") with that line repeated in the question text. Never rely on option previews; if the user answers with free text, follow what it says (see the approval question in the shared reference). Block and mute are visible in effect, and block also removes follows in both directions: say so.
4. On approval, run `xcli <action> <target> --yes`. Claude Code shows its own permission prompt for it; that is expected and may come from the plugin's hook, which shows its reason (see the shared reference). Report the result in one line.

Several targets: list them all in the message and in one `AskUserQuestion` and run one command per target after approval. Each action is billed (see the shared cost rules): check `xcli balance` before the batch and report it afterwards. `bookmark` / `unbookmark` need the OAuth 2.0 login; without it they exit 4 and the error prints a `fix` command (also shown by `xcli auth check createUsersBookmark`; typically `xcli auth login --for bookmarks ...`). Relay that command to the user, do not compose one; see `../setup/SKILL.md`.
