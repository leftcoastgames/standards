#!/usr/bin/env bash
# wait-for.sh — the background-wait one-liner (§7): bounded loop, early exit.
#
#   wait-for.sh <file> <sentinel> [budget-seconds]
#
# Law 1 of the background-wait protocol (AGENTS.md §7): the wait loops
# internally (a few seconds between checks, a bounded budget) and exits
# the moment the sentinel appears in the file — never one fixed sleep
# per call. Exit 0 when the sentinel is seen; exit 1 when the budget is
# spent, pointing at the file and the sentinel. The check interval
# defaults to 5s; WAIT_FOR_INTERVAL overrides it (the tests ride 1s).
set -euo pipefail

file="${1:-}"
sentinel="${2:-}"
budget="${3:-25}"
interval="${WAIT_FOR_INTERVAL:-5}"

# usage — print the invocation and exit 2.
usage() {
	echo "usage: wait-for.sh <file> <sentinel> [budget-seconds]" >&2
	exit 2
}

# is_ready — true when the sentinel has landed in the file.
is_ready() {
	grep -q -- "$sentinel" "$file" 2>/dev/null
}

[ -n "$file" ] && [ -n "$sentinel" ] || usage
case "$budget" in '' | *[!0-9]*) usage ;; esac
case "$interval" in '' | *[!0-9]*) interval=5 ;; esac
[ "$interval" -ge 1 ] || interval=5

elapsed=0
until is_ready; do
	if [ "$elapsed" -ge "$budget" ]; then
		echo "wait-for: budget spent (${budget}s) without '$sentinel' in $file" >&2
		exit 1
	fi
	sleep "$interval"
	elapsed=$((elapsed + interval))
done
echo "wait-for: '$sentinel' seen after ${elapsed}s"
