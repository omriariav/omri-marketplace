---
name: dm
description: |
  List and send X direct messages. Sending asks approval first.
  Use for "/x:dm", "check my DMs", "what did @user DM me", "send a DM to @user".
  NOT for public posts or replies (use tweet).
argument-hint: 'list [--with @user] | send @user <text>'
allowed-tools: Bash(xcli:*), Read, Write, AskUserQuestion
user-invocable: false
---

# DM

Shared rules, including the `--yes` approval rule and passing text through files: `../../references/xcli.md`. DMs work with OAuth 1.0a. On exit 4, tell the user the error's `fix` command (`../setup/SKILL.md`).

- List: `xcli dm list --limit N`, or `xcli dm list --with @user --limit N` for one conversation. Read-only; each message is billed, so keep N small.
- Send: write the message to a temp file (Write tool), then:
  1. `xcli dm send @user --from-file PATH` (no `--yes`) prints the preview and exits 3 (the `{id of @user}` placeholder in the preview is expected; see the shared reference).
  2. Show the recipient and the full text, then `AskUserQuestion` ("Send" / "Edit" / "Cancel").
  3. On approval, re-run the identical command with `--yes`.

Messages sent on the user's behalf are never auto-sent: always show the exact recipient and text first.
