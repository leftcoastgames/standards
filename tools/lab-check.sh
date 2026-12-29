#!/usr/bin/env bash
# lab-check.sh — the dev-loop verb (AGENTS.md §3, #133): dispatch ci.yml to
# the lab, wait once on the conclusion, and fall back cleanly.
#
#	lab-check.sh <repo> <branch> [budget-seconds]
#
#	Checks the repo's runners first (an offline lab declines before any
#	dispatch), dispatches ci.yml on the named branch, then applies the
#	wait-once protocol: one bounded poll on the run's conclusion with
#	early exit. A run still queued at budget end is cancelled and the
#	§3 fallback prints — push and let the hosted PR gate answer, or run
#	locally for a fast red. A run already in progress at budget end is
#	left alive and named: the budget tells no pickup from a slow green.
#	Exit 0 green; 1 red, spent budget, refusal, or lab down; 2 usage.
#	LAB_CHECK_INTERVAL overrides the poll interval (default 15s); the
#	budget arg defaults to 600s.
set -euo pipefail

repo="${1:-}"
branch="${2:-}"
budget="${3:-600}"
interval="${LAB_CHECK_INTERVAL:-15}"
owner="leftcoastgames"

# usage — print the invocation and exit 2.
usage() {
	echo "usage: lab-check.sh <repo> <branch> [budget-seconds]" >&2
	exit 2
}

# fallback — the sanctioned answer when the lab declines (§3).
fallback() {
	echo "lab-check: the lab declined — push and let the hosted PR gate answer, or run locally for a fast red" >&2
}

# runners_online — the count of online runners; 0 when gh fails.
runners_online() {
	gh api "repos/$owner/$repo/actions/runners" \
		--jq '[.runners[] | select(.status == "online")] | length' 2>/dev/null || echo 0
}

[ -n "$repo" ] && [ -n "$branch" ] || usage
case "$budget" in '' | *[!0-9]*) usage ;; esac
case "$interval" in '' | *[!0-9]*) usage ;; esac
[ "$interval" -ge 1 ] || interval=15

online="$(runners_online)"
if [ "$online" -eq 0 ]; then
	echo "lab-check: no online runner on $owner/$repo — the lab is down" >&2
	fallback
	exit 1
fi
echo "lab-check: $online runner(s) online — dispatching ci.yml on $branch"

# the dispatch clock — dated before the call so the found run is this one
after="$(date -u -d '5 seconds ago' '+%Y-%m-%dT%H:%M:%SZ')"
if ! gh workflow run ci.yml --repo "$owner/$repo" --ref "$branch" 2>/dev/null; then
	echo "lab-check: the dispatch refused (ci.yml missing the workflow_dispatch trigger?)" >&2
	fallback
	exit 1
fi

# the registration lag — the run shows up in the list a beat after the dispatch
elapsed=0
run_id=""
while [ -z "$run_id" ]; do
	if [ "$elapsed" -ge 30 ]; then
		echo "lab-check: the dispatched run never registered within 30s" >&2
		fallback
		exit 1
	fi
	sleep "$interval"
	elapsed=$((elapsed + interval))
	run_id="$(gh run list --repo "$owner/$repo" --workflow ci.yml --branch "$branch" \
		--event workflow_dispatch --limit 10 --json databaseId,createdAt \
		--jq "map(select(.createdAt >= \"${after}\")) | .[0].databaseId // empty" 2>/dev/null || true)"
done
echo "lab-check: run $run_id took the dispatch — waiting once (budget ${budget}s)"

# the wait-once — one bounded poll on the conclusion, early exit on completed (§7)
elapsed=0
while :; do
	read -r status conclusion <<< "$(gh run view "$run_id" --repo "$owner/$repo" \
		--json status,conclusion --jq '"\(.status) \(.conclusion // "pending")"' 2>/dev/null \
		|| echo 'pending pending')"
	[ "$status" = "completed" ] && break
	if [ "$elapsed" -ge "$budget" ]; then
		if [ "$status" = "queued" ]; then
			gh run cancel "$run_id" --repo "$owner/$repo" >/dev/null 2>&1 || true
			echo "lab-check: no pickup within ${budget}s — run $run_id cancelled" >&2
			fallback
		else
			echo "lab-check: budget spent with run $run_id in progress — it answers on its own; read it with: gh run view $run_id --repo $owner/$repo" >&2
		fi
		exit 1
	fi
	sleep "$interval"
	elapsed=$((elapsed + interval))
done

url="$(gh run view "$run_id" --repo "$owner/$repo" --json url --jq .url 2>/dev/null || echo "run $run_id")"
if [ "$conclusion" = "success" ]; then
	echo "lab-check: green — $url"
	exit 0
fi
echo "lab-check: red ($conclusion) — $url — rerun locally for the fast loop"
exit 1
