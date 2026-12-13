---
name: user
description: |
  Look up an X profile (bio, counts, pinned post) or show which account the credentials belong to. Read-only.
  Use for "/x:user @handle", "who is @handle", "whoami on X", "which X account am I using".
  NOT for a user's posts (use timeline) or for follow/mute/block (use engage).
argument-hint: '<@handle | id | me>'
allowed-tools: Bash(xcli user:*), Bash(xcli whoami), Bash(xcli whoami:*), Bash(xcli help:*), Read
user-invocable: false
---

# User (read-only)

Shared rules, exit codes and cost: `../../references/xcli.md`. User reads are billed (more than post reads), so look up only the accounts asked about.

- Profile: `xcli user @handle` (also `me` or a numeric id).
- The authenticated account: `xcli whoami`. Use it to confirm which account a post or like will come from before the user approves a write.

For followers, following, lists a user owns and similar, use the `api` skill (`xcli ops --group users`).
