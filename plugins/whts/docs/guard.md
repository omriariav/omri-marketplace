# Keeping an AI agent out of WhatsApp's files

`whts` needs Full Disk Access, and macOS grants Full Disk Access to an app, not to one
program: every process started in that terminal app gets it. An AI agent started there
can read the WhatsApp database directly, without `whts`, its read-only copy or its
privacy rules.

`scripts/whatsapp-guard.sh` starts a command, typically an agent, in a macOS sandbox
that cannot read or write those files. It is a POSIX shell script for macOS with no
dependencies.

```sh
scripts/whatsapp-guard.sh claude --model opus
```

Everything after the command name is passed to it unchanged, and so are its input,
terminal and exit code. Every process the agent starts inherits the sandbox.

The `whts` plugin for Claude Code includes this script, but in a folder whose path
changes with every plugin version, so do not start it from there. Copy the script
from a clone of this repository to a folder of your own, and start it from that copy.

## What it blocks

Reading and writing, including listing a folder or reading a file's details:

- `~/Library/Group Containers/group.net.whatsapp.*`
- `~/Library/Containers/net.whatsapp.*`
- anything named `whts-snapshot-<uid>-*`, wherever it is: the private copies of the
  database that a `whts` running outside the guard makes for the length of one run.
  `<uid>` is your user id. An ordinary file or folder with such a name is blocked too.

Symlinks in `HOME` are resolved, and a WhatsApp entry that is a symlink to a folder
elsewhere is blocked there too. Folders created after the agent starts are covered.

The rules go by path, so everything on the way to a blocked place is held in place:
`Group Containers`, `Containers`, `Library`, `HOME` and every folder up to `/` cannot
be renamed, swapped or removed, in any letter case. If one of them is a symlink, the
link is held as well as every folder and link it leads through, so a later session
still finds the WhatsApp folders where they are. One that does not exist yet is held
once it is made, and cannot be made as a symlink. The same holds on the way to the
target of a symlinked WhatsApp entry and to a blocked terminal socket. Files and other
folders inside them work as usual.

Everything else is allowed.

Inside the guard, `whts` itself cannot read the WhatsApp folder: `whts doctor` reports
`no_access` (exit 3), which is the quickest way to see that the guard is on. Its hint
says that a sandbox such as this one blocks it on purpose, and to run `whts` outside
it. Granting Full Disk Access does not help inside the guard. An agent that meets
this error should tell you, not ask for more access or try to get around the block.

Programs that run with raised privileges (setuid), such as `ps`, `top` and `sudo`, do
not start inside `sandbox-exec`: they fail with `Operation not permitted`. On macOS 26
this was seen for `ps`, `top`, `sudo`, `su`, `at`, `atq`, `atrm`, `crontab`, `quota`
and `traceroute`. The other setuid programs there (`login`, `newgrp`, `batch`) were
not run and are expected to behave the same.

### Using whts when you need it

The guard keeps the agent and `whts` alike away from WhatsApp's files. When a task
needs your messages, either:

- start that agent session without the guard, so it can run `whts` itself; or
- run `whts` yourself in another terminal, save what the task needs to a file, and
  give the agent only that file. For example,
  `whts messages <chat id> --days 7 > week.json`.

### Terminal control

An agent could ask its terminal server to open a new pane, and a new pane is not
guarded. When `TMUX` or `REX_SERVER` is set, the guard blocks connecting to that
socket, so the agent cannot drive tmux or Rex. A socket named through a symlink is
blocked by both names. `--allow-terminal-control` turns this off. Other ways to control a terminal, such as another tmux socket, AppleScript, or
another terminal app's remote control, are not covered.

## It fails closed

Before the command starts, the guard runs a smoke test with the same profile and
parameters as the command, in a separate process:

- every WhatsApp folder that exists must fail to list (the listing goes to
  `/dev/null`, so nothing is printed);
- a probe folder of its own in `TMPDIR`, under the same rule as the folders above a
  WhatsApp folder, must fail to rename;
- a probe with a `whts` snapshot name must fail to be made.

The probes are removed afterwards; no real folder is ever renamed to test the rule. If
a check fails, `sandbox-exec` is missing or cannot start, or this is not macOS, the
guard prints one line and starts nothing. A HOME without WhatsApp folders is fine.

The smoke test does not prove every rule. A listing also fails when the terminal app
has no access to the folder at all, so a passing listing check alone does not show the
folder rule is in effect. The rename and snapshot probes show that the sandbox applies
the profile; the tests in `scripts/guard_test.go` check each rule directly.

The guard's own messages never contain paths or arguments. A command that is found but
cannot be launched, such as a script with a missing interpreter, is reported by
`sandbox-exec` itself: its message can include the command's path, and it exits 71.

| Exit | Meaning |
| --- | --- |
| the command's own | the command ran |
| 2 | usage error, or the command is Codex (see below) |
| 71 | `sandbox-exec` could not launch the command |
| 125 | the guard could not be set up, for example inside another sandbox; nothing was started |
| 127 | the command was not found; nothing was started |

The guard runs every program it uses itself by its absolute path, and drops shell
functions passed in the environment, so nothing earlier in `PATH` can change the
rules. `PATH` is used only to find your command.

`HOME` must be an absolute path to a folder that exists. If `REX_SERVER` is set to
something other than a `unix://` socket, the guard refuses to start rather than leave
it open; use `--allow-terminal-control` to accept that.

## Agents with their own sandbox

macOS cannot start a sandbox inside another one. A command that tries fails with
`sandbox_apply: Operation not permitted`. For the same reason the guard itself cannot
start inside an agent's sandbox: it says so and exits 125.

**Codex** runs each of its commands in its own sandbox, so every command would fail.
The guard refuses to start `codex`. Give Codex a permission profile with the same
denials instead, in `~/.codex/config.toml` (or `$CODEX_HOME/config.toml`):

```toml
default_permissions = "no-whatsapp"

[permissions.no-whatsapp.filesystem]
":root" = "read"
":workspace_roots" = "write"
":tmpdir" = "write"
"~/Library/Group Containers/group.net.whatsapp.*" = "deny"
"~/Library/Group Containers/group.net.whatsapp.*/**" = "deny"
"~/Library/Containers/net.whatsapp.*" = "deny"
"~/Library/Containers/net.whatsapp.*/**" = "deny"
"/private/var/folders/*/*/T/whts-snapshot-*" = "deny"
"/private/var/folders/*/*/T/whts-snapshot-*/**" = "deny"
```

Each folder needs both lines. The first blocks the folder itself, the second
everything in it. With only the second, the folder can still be listed. A deny rule
wins over a write rule. The last two lines cover `whts` copies in the usual
per-user temporary folder only.

The profile covers files only. It has no rule for terminal sockets, so a Codex session
can still drive tmux or Rex if they run there. Renaming a folder above a blocked one
(`Group Containers`, `Library` or `HOME`, in any letter case) was refused in the same
checks, with Codex started in `HOME` and in the folder above it.

Check the profile before relying on it. This should fail with
`Operation not permitted`:

```sh
codex sandbox -- /bin/ls ~/Library/Group\ Containers/group.net.whatsapp.WhatsApp.shared >/dev/null
```

Start Codex without `--sandbox` (`-s`) and never with
`--dangerously-bypass-approvals-and-sandbox`, so the profile applies. These lines
were checked with codex-cli 0.177.4 against invented folders. A later Codex may
change the format, and Codex does not warn about a line it does not understand.

**Claude Code** with its own sandbox turned on has the same problem inside the guard:
its sandboxed commands fail. Turn its sandbox off for a session that runs inside the
guard.

## Limits

- It stops accidents and ordinary snooping, not a determined agent. The agent could
  ask another app to read the files for it, for example by opening a new terminal
  window or using AppleScript, and that app is not guarded.
- Apple marks `sandbox-exec` as deprecated. It works on macOS 26, and the
  guard refuses to start if it is missing or the check above fails.
- Only the folders above are covered. Backups, Time Machine, files you exported with
  `whts export-media`, hard links to WhatsApp's files made before the guard started,
  and any other copy are readable.
- Only the WhatsApp folders under `HOME` as it is set when the guard starts are
  covered.
- Removing Full Disk Access from the terminal app is stronger: it applies to every
  process, with no sandbox involved. `whts` then needs Full Disk Access from another
  app.
