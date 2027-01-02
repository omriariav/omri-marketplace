# Output contract

This document is the contract between `whts` and the programs (and people) that read its
output. Field names, types and exit codes listed here change only with a new
`schema_version`. Anything not listed here, including the whole `text` format, is not
part of the contract.

Status: **v0.1, schema version 1.** Sections marked *provisional* may still change
before the first release.

All names, numbers and messages in the examples are invented. Phone numbers use the
range reserved for fiction, +1 202 555 0100 to 0199.

## Streams

- **stdout** carries the requested result and nothing else.
- **stderr** carries errors and notices. They hold metadata only: an error code, a fixed
  message, a hint, and numbers or schema identifiers. They never hold message text,
  chat or contact names, phone numbers, JIDs, media file names or paths, and they never
  echo a command-line argument back (a bad chat name or an unknown flag is reported as
  "invalid argument", not repeated).
- The **exit code** is authoritative. When it is not 0, treat stdout as incomplete
  (`doctor` is the one command that still prints its report then; see below).

## Formats

Select with `--format json|jsonl|text`. The default is `json`.

### json (default)

One JSON object per run. List commands stream it: items are written as they are read, so
memory stays bounded for very large chats, and the closing fields come after the items.

```json
{"schema_version":1,"command":"chats","items":[
{"id":"12025550100@s.whatsapp.net","phone":"12025550100","name":"Alex Example","kind":"direct","last_message_at":"2026-11-30T18:04:11Z","message_count":42},
{"id":"120363000000000001@g.us","phone":null,"name":"Book Club","kind":"group","last_message_at":"2026-11-29T07:15:00Z","message_count":1280}
],"count":2,"truncated":false,"complete":true}
```

Envelope fields:

| Field | Type | Meaning |
|---|---|---|
| `schema_version` | integer | Version of this contract. `1` for v0.1. |
| `command` | string | `chats`, `messages`, `search`, `export-media` or `doctor`. |
| `items` | array | The records (list commands only). |
| `result` | object | The single record (`doctor` only, instead of `items`). |
| `count` | integer | Number of items written (list commands only). |
| `truncated` | boolean | `true` when `--max` cut the listing and more items exist (list commands only). |
| `complete` | boolean | `true` when the run finished. |
| `error` | object | Present only when a run fails after output started: `{"code": "..."}`. `complete` is then `false`. |

If a run fails after the envelope was opened, `whts` still tries to close the JSON with
`"complete":false` and an `error` member so a parser sees valid JSON, and it exits
non-zero. If a list command fails before any output, stdout is empty.

Strings are valid UTF-8: bytes in the store that are not valid UTF-8 become U+FFFD.
HTML escaping is off, so `<`, `>` and `&` appear as themselves.

### jsonl

One record per line, the same objects as `items` in `json`, with no envelope, header or
trailer. Lines are flushed as they are written. Completeness is known only from the exit
code. `doctor` prints its `result` object as a single line.

jsonl cannot carry `truncated`. When `--max` cuts a jsonl or text listing, `whts` writes
one notice to stderr (metadata only, see "Notices") and still exits 0.

### text

For people. One line per record, local-time timestamps. Not a stable interface: do not
parse it.

Stored values are made safe for a terminal. These are replaced with visible escapes
such as `\x1b` or `\u202e`: C0 controls, DEL, C1 controls, U+202D and U+202E (bidi
overrides), U+2028 and U+2029 (line and paragraph separators), and bytes that are not
valid UTF-8. Other direction marks are kept, since real right-to-left text needs them.
Message text keeps its newlines and tabs, with continuation lines indented; every other
control character in it is escaped. Single-line fields such as names show a newline or
tab as `\n` or `\t`.

## Conventions

- **Timestamps**: RFC 3339, UTC, whole seconds: `2026-11-30T18:04:11Z`. The store holds
  seconds since 2001-01-01 UTC with a fraction; the fraction is dropped for display only.
  Sorting and range filters use the full stored value.
- **Ids**: always JSON strings, even when they look numeric. Treat them as opaque.
- **Absent values**: a field that is listed is always present; an unknown value is
  `null`, never an omitted key. Empty text is `null`, not `""`.
- **Phone numbers**: digits only, country code first, no `+` (`12025550100`).
- **Booleans** are JSON booleans, never 0/1.
- **Enums** are lowercase strings. New enum values may appear in a later release;
  consumers must accept unknown values.
- **Order**: `chats` newest `last_message_at` first; `messages` oldest first (time, then
  id); `search` newest first. A null time sorts last in `chats` and `search` and first
  in `messages`, and never matches `--since`, `--until` or `--days`.
- **Nothing is dropped silently**: every message row in range is printed, including
  system rows and rows of a type `whts` does not know (`type` `unknown`, with
  `raw_type`).
- Keys inside an object are written in the order documented here, but consumers must not
  depend on key order.

## Selecting chats and messages

The `<chat>` argument accepts:

- a chat `id` as printed by `whts chats`;
- the phone-number JID of a chat that the store keeps under an `@lid` id, when
  `LID.sqlite` maps the two;
- `pk:<number>`, the id `whts chats` prints for a chat stored without a JID or whose
  JID another chat shares.

Every `id` that `whts chats` prints opens exactly that chat. An exact id wins over a
phone JID mapped through `LID.sqlite`.

A selector that matches nothing exits 6 with `not_found`; one that matches more than one
chat exits 6 with `ambiguous`.

`--max N` on `messages` keeps the **newest** N messages in the selected range and prints
them oldest first. There is no limit by default. On `chats` and `search` it keeps the
first N in the documented order. `--max` and `--days` take a whole number of at least 1;
for no limit, leave the flag out.

`whts messages <chat> --around ID` prints that message and its neighbours in the same
chat, oldest first, in the same order as `messages`. `ID` is the `id` printed by
`search` or `messages`. `--max N` then counts every printed message, the hit included;
the default is 11. Remaining places split with any extra place after the hit. If one
side has fewer neighbours, the other side fills up, so a full window is printed when
the chat is long enough. `truncated` is true when the chat holds messages outside the
window. JSON and JSONL records stay the same as `messages`; the hit is the item whose
`id` equals `ID`. Text starts the hit line with `> `. `--around` together with
`--since`, `--until` or `--days` is a usage error (exit 2). An `ID` that is not a
decimal number is `invalid_argument` (exit 2). An `ID` that does not exist, or that
belongs to another chat, is `not_found` (exit 6) and prints no content of the other
chat.

### Date ranges

`messages`, `search` and `export-media` for a chat accept `--since` and `--until`.
The start is inclusive and `--until` is exclusive. A date (`YYYY-MM-DD`) means local
midnight at the start of that day. For one local day use
`--since 2024-03-01 --until 2024-03-02`. A local day can span 23 or 25 hours when
the clocks change. RFC 3339 timestamps use their supplied offset. JSON and JSONL
report times in UTC.

`--days N` sets the start to the current local time N calendar days ago. It cannot
be combined with `--since`. When both bounds are present, `--until` must be later
than the start, including one set by `--days`. Otherwise the command exits 2 with
`invalid_argument`. You can use `--until` alone to read earlier messages. A valid
range with no matching messages still succeeds with zero results.

A flag value may not be empty: `--db-dir ""` (for example from an unset shell variable)
is rejected with `invalid_argument` instead of falling back to the WhatsApp folder. The
same holds for `--chat`, `--name` and `--out`.

## Records

### Chat (`chats`)

| Field | Type | Notes |
|---|---|---|
| `id` | string | The chat JID: `12025550100@s.whatsapp.net`, `<id>@lid`, `<id>@g.us`, or `pk:<number>` when the row has no JID or two chats share one. Normally stable across runs, but not promised across re-links: the app has been moving direct chats from a phone JID to an `@lid` JID. |
| `phone` | string or null | For direct chats, from the JID or through `LID.sqlite`. |
| `name` | string or null | Name as stored by the app (contact or group subject). A name that is only a phone number is `null`. |
| `kind` | string | `direct`, `group`, `channel`, `broadcast`, `other`. Derived from the JID domain. |
| `last_message_at` | string or null | Time of the newest dated message. |
| `message_count` | integer | Message rows in the chat, system rows included. |

#### Finding a chat by name

For a named chat, try `whts chats --name "Book Club"` first. If several chats match,
ask the user which one they mean. List chats without `--name` only if nothing matches.

- `--name TEXT` matches a literal substring of the printed `name` field. Spaces
  count and patterns have no special meaning. A null name never matches. The
  filter never searches phone numbers or ids.
- Matching ignores case using Unicode simple case folding. It skips direction
  marks U+200E, U+200F, U+202A–U+202E and U+2066–U+2069 on both sides. The
  printed name stays unchanged.
- Accents and Hebrew vowel points are significant. There is no Unicode
  normalisation. A single `é` matches `É` but differs from `e` plus a combining accent.
- `--kind` and `--name` both apply before `--max`. The newest matching chats come
  first. The result is truncated only if another matching chat exists.
  Zero matches is a successful result.
- Empty text, invalid UTF-8 or any combination of only whitespace and direction
  marks gives `invalid_argument` (exit 2). Errors and truncation notices never
  echo the value.

### Message (`messages`, `search`)

| Field | Type | Notes |
|---|---|---|
| `id` | string | Message id. Accepted by `export-media`. Valid for one installation: a reinstall or re-link of WhatsApp renumbers messages. |
| `chat_id` | string | The chat's `id`. |
| `time` | string or null | When the message was sent; `null` when the store has no date. |
| `from_me` | boolean | Sent from this account. |
| `sender` | object or null | `null` when `from_me` is true or the sender is unknown; else a Sender. |
| `type` | string | `text`, `image`, `video`, `audio`, `document`, `gif`, `sticker`, `contact`, `location`, `poll`, `system`, `deleted`, `unknown`. |
| `raw_type` | integer or null | The stored type number, `null` when the store has no type column. |
| `text` | string or null | Message text, or the caption of an image, video or gif. `null` for system rows. |
| `attachment` | object or null | An Attachment when the message has a media item. |

`search` adds `chat_name` (string or null) after `chat_id`, so results across chats can
be read without a second call.

#### How `search` matches

`whts search <query>` returns the messages whose `text`, exactly as printed, contains
the query. That is the message text, or the caption of an image, video or gif; never a
document title, file name, sender name or chat name. Rows printed with `text` `null`
(system rows, deleted messages) are never found.

- The query is matched as typed: no trimming, no wildcards. `%`, `_` and `\` are
  ordinary characters. A query that is only spaces is an ordinary query.
- Only A–Z and a–z match either case. Every other character matches exactly:
  - Hebrew has no case and matches as typed: `whts search שלום` finds "שלום לכולם".
  - Accented and non-Latin letters are case-sensitive: `whts search café` finds "Café"
    but not "CAFÉ", and `whts search école` does not find "ÉCOLE".
  - There is no Unicode normalisation: an "é" typed as one character does not match an
    "é" stored as "e" plus a combining accent.
  - Stored bytes that are not valid UTF-8 never match. Searching for the replacement
    character (�) does not find those bytes, even if JSON displays them as �.
- Results are newest first (null times last), each the same record as in `messages`
  plus `chat_name`. `--chat` limits the search to one chat (selected as for
  `messages`); `--since`, `--until`, `--days` and `--max` work as for the other
  commands.
- A query that starts with a dash goes after `--`: `whts search -- -5`.
- An empty query, one over 1024 bytes, or one that holds a NUL byte or is not valid
  UTF-8 exits 2 with `invalid_argument`. The query is never printed in an error.

Sender:

| Field | Type | Notes |
|---|---|---|
| `id` | string or null | Sender JID: `<phone>@s.whatsapp.net` or `<id>@lid`. |
| `phone` | string or null | When known from the JID or through `LID.sqlite`. |
| `name` | string or null | The first real name of: the group-member contact name, the saved name of a direct chat with that JID, the push name. Each lookup tries the stored id first, then the same person's other identity (phone or `@lid`) through `LID.sqlite`. A "name" that is only a phone number counts as no name. |

For an incoming message in a direct chat the sender is the chat itself: its `phone` and
`name`, and its JID as `id`. When two chats share that JID the chat's `id` is
`pk:<number>`, but `sender.id` stays the JID.

### Attachment

| Field | Type | Notes |
|---|---|---|
| `kind` | string | `image`, `video`, `audio`, `document`, `gif`, `sticker`, `other`. From the message type; for a type `whts` does not know, from the MIME type. |
| `status` | string | `available`: a regular file inside the media root at the stored path. `pending`: no path is stored, or the file is smaller than the recorded size (not downloaded yet). `missing`: a path is stored but no file is there. `refused`: the stored path is absolute, leaves the media root, contains a backslash, or is not a regular file. |
| `file_name` | string or null | Base name of the stored path. Never a path. `null` when the name contains a control character. |
| `mime_type` | string or null | When the store holds a MIME-shaped value. |
| `size_bytes` | integer or null | Size recorded in the store. |
| `title` | string or null | Document title, when stored. For an image, video or gif the stored caption goes to the message `text` and `title` is `null`, unless the message has both a text and a caption. |

The path of a media file is deliberately not part of the record. Use `export-media` to
get copies in a directory you choose.

### Export result (`export-media`)

| Field | Type | Notes |
|---|---|---|
| `message_id` | string | |
| `chat_id` | string | |
| `status` | string | `copied`, `exists` (a file with the same content is already in the target), `pending`, `missing`, `refused` (the attachment statuses, see Attachment). |
| `output_path` | string or null | The `--out` value as typed, joined with the file name (so a relative `--out` gives a relative path). Set for `copied` and `exists`, else `null`. |
| `size_bytes` | integer or null | Size of the file in the target. Set for `copied` and `exists`, else `null`. |

The argument is a message `id` (a bare decimal number) or a chat selector (anything
else, as for `messages`). A chat gives one result per attachment in range, in time
order. An unknown message or chat exits 6 (`not_found`). A message without an
attachment, or a chat or range without any, is a success with zero results.
`--since`, `--until` and `--days` select a chat's messages; with a message id they are
a usage error (exit 2).

`--out` is used if it exists. If it does not, only its last component is created (mode
0700), and only when its parent exists. These are refused with `invalid_argument`
(exit 2), before anything is created and without printing the path:

- a missing parent, or a target that is not a directory;
- the `--db-dir` folder, WhatsApp's two folders under your home
  (`Library/Group Containers/group.net.whatsapp.WhatsApp.shared` and
  `Library/Containers/net.whatsapp.WhatsApp`), or anything inside them, however it is
  reached (symbolic links, `..`, another letter case);
- a target whose parent folders cannot be checked (for example, one without read
  permission);
- a file system that cannot rename a file without replacing an existing one (some
  FAT-family and network volumes): there `export-media` could not guarantee that it
  never overwrites.

The file name is the base name of the stored path with control characters, `/`, `\`
and `:` removed and leading dots and spaces trimmed; a name that starts with `-` gets a
`_` in front, and an empty one becomes `attachment`. Each file is written under a
temporary name and then renamed, so an interrupted run never leaves a partial file
under the final name.

`export-media` never overwrites an existing file. When the target name is taken by a
file with different content, it adds a number: `photo (2).jpg`. An attachment that is
`pending`, `missing` or `refused` is reported with that status and the run continues
(exit 0). A read error, or an error writing to `--out` (permission, a full disk),
stops the run (`io`, exit 1).

### Doctor (`doctor`)

`result` object; states and counts only, no content and no identifiers. The store's own
identity is reported only as present or not, because people paste doctor output into
public issues.

| Field | Type | Notes |
|---|---|---|
| `access` | boolean | The folder could be read. |
| `chat_storage` | boolean | `ChatStorage.sqlite` is present and readable. |
| `lid` | string | `ok`, `absent`, `unrecognised` (present but not the expected format) or `unreadable`. A problem here alone is never an error: senders then stay `@lid` ids. |
| `schema_ok` | boolean | Every required table and column was found. |
| `missing_required` | array of strings | Sorted, never null. `TABLE` or `TABLE.COLUMN`. |
| `missing_optional` | array of strings | Sorted, never null. Same form. |
| `chats` | integer or null | Number of chats; `null` when they could not be counted. |
| `messages` | integer or null | Number of messages; `null` when they could not be counted. |
| `has_store_id` | boolean | The store records an identity (`Z_METADATA.Z_UUID`). |

`doctor` prints its report on stdout even when it exits non-zero (no access, schema not
recognised, unstable snapshot), with whatever it could establish; the error still goes to
stderr and sets the exit code. In `json` the envelope then has `"complete":false` and the
`error` member.

## Exit codes

| Exit | Error codes | Meaning |
|---|---|---|
| 0 | | Success. Also used when the reader closed stdout early (`whts chats \| head`): `whts` stops, cleans up and exits quietly. |
| 1 | `internal`, `io`, `cleanup_failed` | Unexpected failure (`internal`: a bug, please report the code and version); a read or write failure such as a full disk while copying (`io`); or the private copy of the database could not be removed and nothing else went wrong (`cleanup_failed`). |
| 2 | `usage`, `invalid_argument` | Bad command line: unknown command or flag, bad value, missing argument. |
| 3 | `no_access`, `source_missing` | The WhatsApp folder or database is missing, or reading it was denied: by a sandbox such as `whatsapp-guard.sh`, on purpose (run `whts` outside it), or because the terminal app lacks Full Disk Access. |
| 4 | `schema_unrecognised` | A required table or column is missing, or `ChatStorage.sqlite` is not a database at all; the app may have changed its format. |
| 5 | `snapshot_unstable` | The database kept changing while it was copied; retry, or quit WhatsApp. |
| 6 | `not_found`, `ambiguous` | The chat or message selector matched nothing, or more than one chat. |
| 7 | `not_implemented` | The command is not built yet. |
| 130 | `interrupted` | Stopped by Ctrl-C (SIGINT), SIGTERM or SIGHUP (the terminal closed), after cleaning up. |

## Errors and notices on stderr

With `--format json` or `jsonl` an error is one JSON line:

```json
{"error":{"code":"no_access","exit_code":3,"message":"cannot read the WhatsApp folder","hint":"a sandbox such as whatsapp-guard.sh blocks this on purpose: run whts outside it; otherwise grant Full Disk Access to the app that runs whts (System Settings > Privacy & Security), then retry"}}
```

With `--format text` it is `whts: no_access: cannot read the WhatsApp folder` followed
by a `hint:` line. An optional `details` object adds numbers or schema identifiers (for
example `{"missing_required":2}`), never user data.

A notice reports something worth knowing on a successful run. It has the same shape
with `notice` in place of `error` and no `exit_code`:

```json
{"notice":{"code":"truncated","message":"output stopped at --max; more items exist","details":{"max":50}}}
```

In text: `whts: notice: truncated: output stopped at --max; more items exist (max=50)`.

Notice codes:

| Code | When |
|---|---|
| `truncated` | `--max` cut a `jsonl` or `text` listing and more items exist. The run exits 0. |
| `cleanup_failed` | The private copy of the database could not be removed, and another error is being reported. That other error sets the exit code and the `error` code. The hint says a private temporary copy may remain and that the next `whts` run removes it; no path is printed. When the cleanup failure is the only error, it is reported as the error `cleanup_failed` (exit 1) instead of a notice. |
