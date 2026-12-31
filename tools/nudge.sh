#!/usr/bin/env bash
# nudge.sh — the long-lane watcher (§7): an unbounded detached sentinel watch
# that pings the human through ntfy the moment the job lands.
#
#	nudge.sh <file> <sentinel>
#
#	Returns at once, leaving a detached watcher that loops until the
#	sentinel appears in the file — however long that takes (the watch is
#	unbounded; the multi-hour epic is the target case) — then sends ONE
#	ntfy push and exits. Config: NTFY_TOPIC (required) and NTFY_URL
#	(default https://ntfy.sh) load from ~/projects/shared/.env
#	(NUDGE_CONFIG overrides the path; the tests ride it). The topic is a
#	credential — it is never echoed. NUDGE_STATE_DIR (default
#	~/.cache/lcg-nudge) holds the log and the watcher registry; a live
#	watcher on the same file+sentinel answers "already watching" and no
#	second watcher spawns. The repo name is the basename of the working
#	directory. Exit 0 registered, already watching, or already landed;
#	1 no config; 2 usage. The child verb: --watch <file> <sentinel>
#	<pidfile> (it takes the config from its environment).
set -euo pipefail

cmd="${1:-}"
if [ "$cmd" = "--watch" ]; then
	file="${2:-}"
	sentinel="${3:-}"
	pidfile="${4:-}"
else
	file="${1:-}"
	sentinel="${2:-}"
fi
interval="${NUDGE_INTERVAL:-15}"
state_dir="${NUDGE_STATE_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/lcg-nudge}"
url="${NTFY_URL:-https://ntfy.sh}"
topic="${NTFY_TOPIC:-}"

# usage — print the invocation and exit 2.
usage() {
	echo "usage: nudge.sh <file> <sentinel>" >&2
	exit 2
}

# is_ready — true when the sentinel has landed in the file.
is_ready() {
	grep -q -- "$sentinel" "$file" 2>/dev/null
}

# log_line — append one timestamped line to the nudge log.
log_line() {
	printf '%s %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$1" >> "$state_dir/nudge.log"
}

# notify — ONE ntfy push, three attempts; the topic stays out of all output.
notify() {
	attempt=0
	while :; do
		if curl -sS -m 10 -H "Title: $1" -H "Priority: 4" -H "Tags: bell" \
			--data "$2" "$url/$topic" >/dev/null 2>&1; then
			return 0
		fi
		attempt=$((attempt + 1))
		if [ "$attempt" -ge 3 ]; then
			return 1
		fi
		sleep 2
	done
}

# load_config — source the shared env; require the topic; never echo it.
load_config() {
	local config="${NUDGE_CONFIG:-$HOME/projects/shared/.env}"
	if [ -f "$config" ]; then
		# the path is the machine's business; shellcheck looks away
		. "$config"
	fi
	if [ -z "${NTFY_TOPIC:-}" ]; then
		echo "nudge: no ntfy config — NTFY_TOPIC missing (looked in $config)" >&2
		exit 1
	fi
}

[ -n "$file" ] && [ -n "$sentinel" ] || usage
case "$interval" in '' | *[!0-9]*) interval=15 ;; esac
[ "$interval" -ge 1 ] || interval=15
repo="$(basename "$PWD")"

if [ "$cmd" = "--watch" ]; then
	# the child — one unbounded loop, one push, then the registry entry dies
	mkdir -p "$state_dir"
	start="$(date +%s)"
	until is_ready; do
		sleep "$interval"
	done
	elapsed="$(($(date +%s) - start))"
	line="$(grep -m1 -- "$sentinel" "$file" 2>/dev/null || true)"
	line="${line:0:200}"
	body="$file after ${elapsed}s"
	if [ -n "$line" ]; then
		body="$body
$line"
	fi
	notify "nudge: $repo job landed" "$body" \
		|| log_line "notify FAILED repo=$repo file=$file"
	log_line "landed repo=$repo elapsed=${elapsed}s file=$file"
	if [ -n "$pidfile" ]; then
		rm -f "$pidfile"
	fi
	exit 0
fi

# a landed sentinel needs no watcher and no ping.
if is_ready; then
	echo "nudge: '$sentinel' already in $file — no watcher, no ping"
	exit 0
fi

load_config
url="${NTFY_URL:-https://ntfy.sh}"
topic="${NTFY_TOPIC:-}"
export NTFY_URL NTFY_TOPIC NUDGE_INTERVAL NUDGE_STATE_DIR
mkdir -p "$state_dir"

key="$(printf '%s|%s' "$file" "$sentinel" | md5sum | cut -d' ' -f1)"
pidfile="$state_dir/watch-$key.pid"

# a live watcher on the same file+sentinel answers; a dead one is replaced.
if [ -f "$pidfile" ] && kill -0 "$(cat "$pidfile")" 2>/dev/null; then
	echo "nudge: already watching (pid $(cat "$pidfile")) — one ping will do"
	exit 0
fi

# spawn detached — nohup and disown, all three fds closed; the child pings and dies.
nohup "$0" --watch "$file" "$sentinel" "$pidfile" >/dev/null 2>&1 </dev/null &
child=$!
disown 2>/dev/null || true
echo "$child" > "$pidfile"
echo "nudge: watcher pid $child registered — one ping when '$sentinel' lands in $file"
echo "nudge: close the turn or work in parallel — never a second wait on this job"
