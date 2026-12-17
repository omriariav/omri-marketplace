#!/bin/sh
# whatsapp-guard.sh: start a command, typically an AI agent, in a macOS
# sandbox that cannot read or write WhatsApp's files. See docs/guard.md.
#
#   scripts/whatsapp-guard.sh claude --model opus
#
# Exit codes: the command's own code once it has started; 2 for a usage
# error; 125 when the guard cannot be set up; 127 when the command is not
# found. Nothing is started unless the guard is in place. Messages never
# contain paths or arguments.

set -u

# Nothing in the environment may change what the guard runs: every program
# it runs itself has an absolute path (PATH finds only the user's command),
# and functions imported from the environment cannot stand in for builtins.
# The script uses "test", never "[": bash cannot unset a function named "[".
unset -f cd command echo printf pwd test 2>/dev/null || :
IFS=$(printf ' \t\n.')
IFS=${IFS%.}

sandbox=/usr/bin/sandbox-exec

# fail CODE MESSAGE
fail() {
	printf 'whatsapp-guard: %s\n' "$2" >&2
	exit "$1"
}

usage() {
	/bin/cat <<'EOF'
usage: whatsapp-guard.sh [--allow-terminal-control] [--] command [argument ...]

Starts the command in a macOS sandbox that cannot read or write WhatsApp's
folders or the private copies a running whts makes. The command's arguments,
input, terminal and exit code pass through unchanged.

  --allow-terminal-control  do not block the tmux or Rex socket named by
                            TMUX or REX_SERVER
  -h, --help                show this help

See docs/guard.md in the whts repository.
EOF
}

allow_terminal=0
while test $# -gt 0; do
	case $1 in
	--allow-terminal-control)
		allow_terminal=1
		shift
		;;
	-h | --help)
		usage
		exit 0
		;;
	--)
		shift
		break
		;;
	-*) fail 2 "unknown option; see --help" ;;
	*) break ;;
	esac
done
test $# -gt 0 || fail 2 "no command given; see --help"
case $1 in
'' | -*) fail 2 "the command must be a name or a path; see --help" ;;
esac

# Codex runs every command in its own sandbox, and macOS cannot start one
# sandbox inside another.
name=$(printf '%s' "${1##*/}" | /usr/bin/tr '[:upper:]' '[:lower:]')
if test "$name" = codex; then
	fail 2 "Codex cannot run inside this guard; nothing was started; docs/guard.md has a Codex permission profile instead"
fi

test "$(/usr/bin/uname -s 2>/dev/null)" = Darwin || fail 125 "this guard runs on macOS only; nothing was started"
test -x "$sandbox" || fail 125 "sandbox-exec is missing; nothing was started"
# macOS cannot start a sandbox inside another one.
"$sandbox" -p '(version 1) (allow default)' /usr/bin/true </dev/null >/dev/null 2>&1 ||
	fail 125 "sandbox-exec cannot start here, possibly because this shell is already sandboxed; nothing was started"
command -v "$1" >/dev/null 2>&1 || fail 127 "command not found; nothing was started"

# resolve DIR: set $resolved to DIR with every symlink resolved; fails if
# DIR is not a directory. The sandbox matches resolved paths only. The
# trailing "." keeps a path that ends in a newline intact.
resolve() {
	resolved=$(cd -P -- "$1" 2>/dev/null && pwd -P && echo .) || return 1
	resolved=${resolved%?.}
}

# quote WORD: set $quoted to WORD in single quotes, safe to pass to eval.
quote() {
	rest=$1
	quoted=
	while :; do
		case $rest in
		*\'*)
			quoted=$quoted${rest%%\'*}"'\\''"
			rest=${rest#*\'}
			;;
		*)
			quoted="'$quoted$rest'"
			return
			;;
		esac
	done
}

# Every path reaches the profile as a -D parameter, never as profile text,
# so a quote, space or parenthesis in a path cannot change the rules.
params=
rules=
count=0
param() {
	key=P$count
	count=$((count + 1))
	quote "$key=$1"
	params="$params -D $quoted"
}

# deny_names DIR PREFIX: deny every entry of DIR whose name starts with
# PREFIX, and everything below it.
deny_names() {
	param "$1"
	rules="$rules(deny file-read* file-write* (prefix (string-append (param \"$key\") \"/$2\")))
"
}

deny_tree() {
	param "$1"
	rules="$rules(deny file-read* file-write* (subpath (param \"$key\")))
"
}

deny_socket() {
	param "$1"
	rules="$rules(deny network-outbound (remote unix-socket (path-literal (param \"$key\"))))
"
}

# deny_moves PATH: PATH cannot be renamed, swapped or removed, and cannot be
# created as a symlink. The rules above go by path, so moving a folder that
# holds a blocked place would otherwise move it out of their reach.
deny_moves() {
	param "$1"
	rules="$rules(deny file-write-unlink (literal (param \"$key\")))
(deny file-write-create (require-all (literal (param \"$key\")) (vnode-type SYMLINK)))
"
}

# walk PATH: follow the absolute PATH one entry at a time, as the kernel
# does, and deny_moves every entry on the way: each folder, each symlink and
# every entry a symlink leads through, up from the root. Set $walked to the
# path with every symlink resolved. A part that does not exist yet is taken
# as named, so it is held once made and cannot be made as a symlink.
walk() {
	walked=/
	todo=$1
	links=0
	deny_moves /
	while :; do
		todo=${todo#"${todo%%[!/]*}"}
		test -n "$todo" || return 0
		case $todo in
		*/*)
			part=${todo%%/*}
			todo=${todo#*/}
			;;
		*)
			part=$todo
			todo=
			;;
		esac
		case $part in
		.) continue ;;
		..)
			walked=${walked%/*}
			walked=${walked:-/}
			continue
			;;
		esac
		entry=${walked%/}/$part
		deny_moves "$entry"
		if test -L "$entry"; then
			links=$((links + 1))
			test "$links" -le 32 || fail 125 "too many symlinks on a guarded path; nothing was started"
			link=$(/usr/bin/readlink -- "$entry" && echo .) ||
				fail 125 "cannot read a symlink on a guarded path; nothing was started"
			link=${link%?.}
			case $link in
			/*) walked=/ ;;
			esac
			todo=$link/$todo
		else
			walked=$entry
		fi
	done
}

# The proof lists each WhatsApp folder that exists; every listing must fail.
proof_dirs=
proof_count=0

# guard_folders DIR PREFIX: deny PREFIX* in DIR, by its resolved path, and
# hold every entry on the way to DIR in place, symlinks included, so a later
# session still finds the folders where they are. An entry that is a symlink
# to a folder elsewhere is denied there too, in the same way.
guard_folders() {
	walk "$1"
	dir=$walked
	deny_names "$dir" "$2"
	for entry in "$dir/$2"*; do
		test -e "$entry" || test -L "$entry" || continue
		quote "$entry"
		proof_dirs="$proof_dirs $quoted"
		proof_count=$((proof_count + 1))
		if test -L "$entry"; then
			walk "$entry"
			deny_tree "$walked"
		fi
	done
}

case ${HOME:-} in
/*) ;;
*) fail 125 "HOME is not set to an absolute path; nothing was started" ;;
esac
resolve "$HOME" || fail 125 "cannot resolve HOME; nothing was started"
guard_folders "$HOME/Library/Group Containers" group.net.whatsapp.
guard_folders "$HOME/Library/Containers" net.whatsapp.

# Private copies made by a whts running outside the guard. The user id comes
# from /usr/bin/id, never from PATH: a wrong id would leave them readable.
uid=$(/usr/bin/id -u)
case $uid in
'' | *[!0-9]*) fail 125 "cannot read the user id; nothing was started" ;;
esac
quote "UID=$uid"
params="$params -D $quoted"
rules="$rules(deny file-read* file-write* (regex (string-append \"/whts-snapshot-\" (param \"UID\") \"-\")))
"

# socket PATH: deny connecting to the socket, by its path as given and with
# every symlink resolved, the last part included, and hold every entry on
# the way in place, the socket and any symlink to it included.
socket() {
	case $1 in
	/*) ;;
	*) fail 125 "the terminal socket path is not absolute; nothing was started; see --allow-terminal-control" ;;
	esac
	deny_socket "$1"
	walk "$1"
	test "$walked" = "$1" || deny_socket "$walked"
}

# unescape URL-PATH: set $unescaped to URL-PATH with %XX escapes decoded.
unescape() {
	rest=$1
	unescaped=
	while test -n "$rest"; do
		case $rest in
		%00*) fail 125 "the Rex socket path is not usable; nothing was started; see --allow-terminal-control" ;;
		%[0-9A-Fa-f][0-9A-Fa-f]*)
			hex=${rest#%}
			hex=${hex%"${hex#??}"}
			# shellcheck disable=SC2059 # the format is a single octal escape
			byte=$(printf "\\$(printf '%03o' "0x$hex")"; echo .)
			unescaped=$unescaped${byte%.}
			rest=${rest#%??}
			;;
		*)
			unescaped=$unescaped${rest%"${rest#?}"}
			rest=${rest#?}
			;;
		esac
	done
}

if test "$allow_terminal" = 0; then
	# TMUX is "socket,pid,session"; the socket path may contain commas.
	if test -n "${TMUX:-}"; then
		path=${TMUX%,*}
		socket "${path%,*}"
	fi
	if test -n "${REX_SERVER:-}"; then
		case $REX_SERVER in
		unix://*) ;;
		*) fail 125 "REX_SERVER is not a unix socket; nothing was started; see --allow-terminal-control" ;;
		esac
		unescape "${REX_SERVER#unix://}"
		socket "$unescaped"
	fi
fi

# Probes for the proof, in a fresh folder of our own in TMPDIR: "held" gets
# the same rule as the folders above a WhatsApp folder, and "whts-snapshot-
# <uid>-probe" (not made yet) falls under the snapshot rule.
tmp=${TMPDIR:-/tmp}
resolve "$tmp" || fail 125 "cannot resolve the temporary folder; nothing was started"
probe_root=$(/usr/bin/mktemp -d "$resolved/whatsapp-guard.XXXXXX" 2>/dev/null) ||
	fail 125 "cannot use the temporary folder; nothing was started"
cleanup() {
	/bin/rm -rf -- "$probe_root"
}
trap 'cleanup; exit 125' HUP INT TERM
if ! resolve "$probe_root" || ! /bin/mkdir -- "$resolved/held" 2>/dev/null; then
	cleanup
	fail 125 "cannot use the temporary folder; nothing was started"
fi
held=$resolved/held
snap_probe=$resolved/whts-snapshot-$uid-probe
deny_moves "$held"

profile="(version 1)
(allow default)
$rules"

# The proof runs with the same profile and parameters as the command, as a
# separate process so its probes can be removed afterwards. No WhatsApp
# folder may be listed, "held" may not be renamed and the snapshot probe
# may not be made. It prints nothing, and its shell starts with an empty
# environment, so nothing imported can change it.
# shellcheck disable=SC2016 # expanded by the inner shell
proof='
n=$1
shift
while test "$n" -gt 0; do
	/bin/ls -a -- "$1" >/dev/null 2>&1 && exit 1
	shift
	n=$((n - 1))
done
/bin/mv -- "$1" "$1.moved" 2>/dev/null && exit 1
/bin/mkdir -- "$2" 2>/dev/null && exit 1
exit 0
'
(
	# sandbox-exec -p PROFILE -D ... -- /usr/bin/env -i /bin/sh -c PROOF
	# NAME COUNT DIR... HELD SNAPSHOT. $params and $proof_dirs hold quoted
	# words only.
	eval "set -- $params --"
	set -- "$@" /usr/bin/env -i /bin/sh -c "$proof" whatsapp-guard "$proof_count"
	eval "set -- \"\$@\" $proof_dirs"
	exec "$sandbox" -p "$profile" "$@" "$held" "$snap_probe"
) </dev/null >/dev/null 2>&1
proved=$?
cleanup
trap - HUP INT TERM
test "$proved" = 0 || fail 125 "the sandbox check failed; nothing was started"

# sandbox-exec -p PROFILE -D ... -- COMMAND ARGUMENT...: the command's own
# arguments are never re-split.
eval "set -- $params -- \"\$@\""
exec "$sandbox" -p "$profile" "$@"
