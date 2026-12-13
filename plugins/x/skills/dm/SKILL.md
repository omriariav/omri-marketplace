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
  2. Confirm the sending account with `xcli whoami`. Show the recipient and the full text in the message, then `AskUserQuestion` ("Send" / "Edit" / "Cancel") with the recipient and the full text repeated in the question. Never rely on option previews; if the user answers with free text, follow what it says (see the approval question in the shared reference).
  3. On approval, run `xcli dm send @user --from-file PATH --yes`. Claude Code shows its own permission prompt for it; that is expected and may come from the plugin's hook, which shows its reason (see the shared reference).

If `xcli dm list` or `xcli dm send` fails with exit 5, status 403, a `type` ending in `oauth1-permissions` and the detail "Your client app is not configured with the appropriate oauth1 app permissions for this endpoint", the X app lacks the Direct Messages permission. Do not retry. Tell the user the fix: in the X developer portal, open the app's settings, then user authentication settings, set app permissions to "Read and write and Direct message", then regenerate the access token and secret and store them again with `xcli auth setup` (they run it themselves; see `../setup/SKILL.md`).

Messages sent on the user's behalf are never auto-sent: always show the exact recipient and text first. Sending is billed too (see the shared cost rules); before sending to several people, check `xcli balance` and report it afterwards.
