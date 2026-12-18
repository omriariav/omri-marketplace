---
description: List or send X direct messages (sending asks first).
argument-hint: 'list [--with @user] | send @user <text>'
allowed-tools: Bash(xcli dm list), Bash(xcli dm list:*), Bash(xcli preview:*), Bash(xcli whoami), Bash(xcli whoami:*), Bash(xcli balance), Bash(xcli balance:*), Bash(xcli help:*), Read, AskUserQuestion
---

Execute the **dm** skill: read `${CLAUDE_PLUGIN_ROOT}/skills/dm/SKILL.md` and follow it. Treat `$ARGUMENTS` as its input. Shared rules are in `${CLAUDE_PLUGIN_ROOT}/references/xcli.md`.
