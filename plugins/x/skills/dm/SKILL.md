---
name: dm
description: |
  List and send X direct messages. Sending asks approval first.
  Use for "/x:dm", "check my DMs", "what did @user DM me", "send a DM to @user".
  NOT for public posts or replies (use post).
argument-hint: 'list [--with @user] | send @user <text>'
allowed-tools: Bash(xcli dm list), Bash(xcli dm list:*), Bash(xcli preview:*), Bash(xcli whoami), Bash(xcli whoami:*), Bash(xcli balance), Bash(xcli balance:*), Bash(xcli help:*), Read, AskUserQuestion
user-invocable: false
---

# DM

Shared rules, including the `--yes` approval rule and passing text through files: `../../references/xcli.md`. DMs work with OAuth 1.0a. On exit 4, tell the user the error's `fix` command (`../setup/SKILL.md`).

- List: `xcli dm list --limit N`, or `xcli dm list --with @user --limit N` for one conversation. Read-only; each message is billed, so keep N small.
- Send: write the message to a temp file (Write tool; it may prompt for permission, which is expected), then:
  1. `xcli preview dm send @user --from-file PATH` prints the request (the `{id of @user}` placeholder in the preview is expected; see the shared reference).
  2. Confirm the sending account with `xcli whoami`. Show the recipient and the full text, then `AskUserQuestion` ("Send" / "Edit" / "Cancel").
  3. On approval, run `xcli dm send @user --from-file PATH --yes`. Claude Code shows its own permission prompt for it; that is expected and may come from the plugin's hook, which shows its reason (see the shared reference).

Messages sent on the user's behalf are never auto-sent: always show the exact recipient and text first. Sending is billed too (see the shared cost rules); before sending to several people, check `xcli balance` and report it afterwards.
