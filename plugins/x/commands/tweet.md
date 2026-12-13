---
description: Draft, preview and post to X: single posts, threads, replies, quotes, media; asks approval first.
argument-hint: '<text or topic to post>'
allowed-tools: Bash(xcli count:*), Bash(xcli read:*), Bash(xcli preview:*), Bash(xcli whoami), Bash(xcli whoami:*), Bash(xcli help:*), Read, AskUserQuestion
---

Execute the **tweet** skill: read `${CLAUDE_PLUGIN_ROOT}/skills/tweet/SKILL.md` and follow it. Treat `$ARGUMENTS` as its input. Shared rules are in `${CLAUDE_PLUGIN_ROOT}/references/xcli.md`.
