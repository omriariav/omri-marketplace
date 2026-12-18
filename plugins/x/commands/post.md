---
description: Draft, preview and post to X: single posts, threads, replies, quotes, media; asks approval first.
argument-hint: '<text or topic to post>'
allowed-tools: Bash(xcli count:*), Bash(xcli read:*), Bash(xcli preview:*), Bash(xcli whoami), Bash(xcli whoami:*), Bash(xcli balance), Bash(xcli balance:*), Bash(xcli help:*), Read, AskUserQuestion
---

Execute the **post** skill: read `${CLAUDE_PLUGIN_ROOT}/skills/post/SKILL.md` and follow it. Treat `$ARGUMENTS` as its input. Shared rules are in `${CLAUDE_PLUGIN_ROOT}/references/xcli.md`. The plugin data directory is `${CLAUDE_PLUGIN_DATA}`; the skill keeps the learned-voice file there.
