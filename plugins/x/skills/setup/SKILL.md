---
name: setup
description: |
  Install xcli and configure X API credentials (OAuth 1.0a keys, OAuth 2.0 login, bearer token), and fix xcli auth errors.
  Use for "/x:setup", "set up X", "xcli not found", "xcli auth error", "log in to X for bookmarks/DMs", or when another /x skill points here (exit code 4).
  NOT for using X (post, read, search, ...); other skills do that.
argument-hint: '[status | keys | login | bearer]'
allowed-tools: Bash(xcli:*), Bash(command:*), Bash(go:*), Bash(make:*), Read, AskUserQuestion
user-invocable: false
---

# Setup - install and credentials

Shared rules and exit codes: `../../references/xcli.md`. Secrets never pass through the conversation: do not ask the user to paste keys or tokens, and do not read credential files.

## 1. Binary

`command -v xcli`. If missing:
- `go install github.com/omriariav/xcli/cmd/xcli@latest` (the repo is private for now; this needs access to it).
- Fallback: in a local checkout of the xcli repo, `make install`.
- Make sure `$(go env GOPATH)/bin` is on PATH. Then `xcli version` to confirm.

## 2. Status

`xcli auth status` (no network, no secrets) shows each scheme: OAuth 1.0a, OAuth 2.0 (with granted scopes and expiry), bearer.

## 3. Credentials

Most operations work with OAuth 1.0a alone. OAuth 2.0 is needed only for the few that accept nothing else (creating and deleting bookmarks, and a handful of account, calls, spaces and DM-media operations); `xcli auth check <operation>` is authoritative and never needs a list kept here.

- **OAuth 1.0a (posting, reading, nearly everything)**: `xcli auth setup` opens native hidden dialogs on macOS, or hidden prompts in a terminal (tell the user to run it with `! xcli auth setup` if it needs one). Keys come from developer.x.com, app, Keys and Tokens (consumer key/secret plus access token/secret with Read and Write permission). Alternatively the env vars `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_TOKEN_SECRET`.
- **OAuth 2.0, least privilege**: granted in small pieces. `xcli auth scopes` lists presets (`read`, `post`, `bookmarks`, `likes`, `follows`, `lists`, `dm`, ...) and scopes, marking what is granted. `xcli auth login --client-id ID` asks only for the minimum; `--for <preset|operationId>` grants what a feature needs; `--add` extends the existing grant (without it a login replaces it); `--readonly` drops write scopes; `--no-browser` prints the URL. A confidential client adds `--client-secret-stdin`.
  The login opens a browser and needs the app's OAuth 2.0 client id and the callback `http://127.0.0.1:8739/callback` registered under "User authentication settings" in the developer portal. **The user runs it** (suggest `! xcli auth login ...`); the agent proposes the command and does not try to complete the flow.
- **Bearer (app-only reads)**: `xcli auth bearer` derives one from the OAuth 1.0a keys; `--token-stdin` stores one the user pipes in.
- **Remove**: `xcli auth logout` needs one of `--oauth1`, `--oauth2`, `--bearer`, `--all`, and `--yes`. It deletes stored credentials, so follow the approval rule: run it without `--yes` to show what would be removed, ask, then add `--yes`.

## 4. Existing users and the macOS keychain

Credentials stored by the old plugin (keychain service `x-api`) are read by `xcli` as they are. The first read of each credential triggers a macOS approval dialog. If an `xcli` command fails with an auth error mentioning keychain approval, tell the user to run this in their own terminal and choose "Always Allow" on each dialog:

```
XCLI_KEYCHAIN_TIMEOUT=0 xcli auth status
```

Then retry the original command.

## Exit 4 from another skill

The error's `fix` field holds the exact command. Tell the user that command rather than composing one. To look ahead, `xcli auth check <operation>` says (no network) whether it can run and what fixes it; `xcli auth status` shows what is configured. Keychain approval error: section 4. 401/403 from the API: the keys are invalid or the app lacks the permission (check Read and Write in the developer portal).
