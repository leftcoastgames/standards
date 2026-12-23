#!/usr/bin/env bash
# pr.sh — the fleet's one PR verb (AGENTS.md §7/§9: the PR flow is the
# only door into main).
#
#   pr.sh start <issue#>           open an issue as a linked branch
#                                  (<N>-kebab-title, Development-linked)
#   pr.sh create [extra gh args]   push the branch to github + open the PR
#                                  (issue branches carry Closes #N in the
#                                  opened body — composed pre-create, #82)
#   pr.sh status                   the PR for the current branch + its checks
#   pr.sh merge                    wait out mergeability (#75), rebase-merge,
#                                  sync the gitea mirror (the mirror-sync
#                                  API — the 10m pull catches up anyway),
#                                  delete the branch everywhere
#
# The court is github (leftcoastgames/<repo> — the folder is the repo
# name); gitea is the private pull mirror (10m interval). The gitea
# token is read for the mirror-sync poke on merge; nothing pushes to
# gitea anymore (mirrors are pull-only).
#
# The gate before `merge`: local check green AND CI green on the PR —
# branch protection enforces the CI leg once required checks exist.
set -euo pipefail

cmd="${1:-}"; shift || true
repo="$(basename "$(git rev-parse --show-toplevel)")"
branch="$(git branch --show-current)"
# the github remote is found by URL, not name — the fleet layout rides
# origin=github ssh (2026-12-20); older clones may still name it `github`
gh_remote="$(git remote -v | awk '$3 == "(fetch)" && $2 ~ /github\.com/ {print $1; exit}')"
[ -n "$gh_remote" ] || { echo "ERROR: no github.com remote found" >&2; exit 1; }

case "$cmd" in
start)
	issue="${1:-}"
	[ -n "$issue" ] || { echo "usage: pr.sh start <issue-number>" >&2; exit 1; }
	title="$(gh issue view "$issue" --repo "leftcoastgames/$repo" --json title --jq .title)"
	slug="$(printf '%s' "$title" | tr '[:upper:]' '[:lower:]' \
		| sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//' | cut -c1-40 | sed -E 's/-+$//')"
	[ -n "$slug" ] || slug="work"
	branch="$issue-$slug"
	echo "==> opening issue #$issue as $branch (Development link + checkout)"
	gh issue develop "$issue" --repo "leftcoastgames/$repo" --name "$branch" --checkout
	echo "==> branch ready: $branch — commit your work, then standards/tools/pr.sh create"
	;;
create)
	if [ "$branch" = "main" ] || [ "$branch" = "master" ]; then
		echo "ERROR: you are on $branch — ride a feature branch (AGENTS.md §9)" >&2
		exit 1
	fi
	echo "==> pushing $branch to github ($gh_remote)"
	git push -u "$gh_remote" "$branch"
	# the body composes BEFORE the create (#82): the opened event's body
	# snapshot must already carry the flow-law Closes link — the old
	# post-create append raced the flow gate's snapshot read, and reruns
	# replay the stale payload (no self-heal). One call, one body.
	first_sha="$(git rev-list --reverse "$gh_remote/main"..HEAD | head -1)"
	if [ -z "$first_sha" ]; then
		echo "ERROR: no commits between main and $branch — commit first" >&2
		exit 1
	fi
	title="$(git log -1 --format='%s' "$first_sha")"
	body="$(git log -1 --format='%b' "$first_sha")"
	full="$title
$body"
	case "$branch" in
		[0-9]*-*)
			n="${branch%%-*}"
			case "$n" in
				''|*[!0-9]*) ;;
				*)
					# the BODY is what the gate greps and what
					# closes the issue — a title citation like
					# "(#N)" in the conventional subject is not
					# enough. Append unless the body cites #$n.
					if ! printf '%s' "$body" | grep -qE "#$n([^0-9]|$)"; then
						body="$body
Closes #$n"
					fi
					;;
			esac
			;;
	esac
	echo "==> opening the PR"
	gh pr create --repo "leftcoastgames/$repo" --base main --head "$branch" \
		--title "$title" --body "$body" "$@"
	gh pr view "$branch" --repo "leftcoastgames/$repo"
	;;
status)
	gh pr view --repo "leftcoastgames/$repo" --json number,title,state,mergeable,reviewDecision \
		--template '{{.number}}  {{.title}}  [{{.state}} mergeable={{.mergeable}}]' 2>/dev/null \
		|| gh pr status --repo "leftcoastgames/$repo"
	gh pr checks --repo "leftcoastgames/$repo" || true
	;;
merge)
	if [ "$branch" != "main" ]; then
		echo "==> merging PR for $branch (rebase)"
		pr_number="$(gh pr view "$branch" --repo "leftcoastgames/$repo" --json number --jq .number)"
		# the pre-flight (#75): mergeability is computed async after a
		# push — a merge fired inside the window 405s with phantom
		# conflicts. Bounded wait (§7): early exit on MERGEABLE, env
		# budget/interval for the tests, protection stays the court.
		budget="${PR_MERGE_BUDGET:-300}"
		deadline=$((SECONDS + budget))
		while :; do
			read -r mg red <<< "$(gh pr view "$branch" --repo "leftcoastgames/$repo" \
				--json mergeable,statusCheckRollup --jq \
				'"\(.mergeable) \([.statusCheckRollup[] | select(.status == "COMPLETED" and .conclusion != "SUCCESS" and .name != null)] | length)"')"
			[ "$mg" = "MERGEABLE" ] && break
			[ "$SECONDS" -ge "$deadline" ] && {
				echo "ERROR: mergeability never settled within ${budget}s (mergeable=$mg, red=$red) — inspect the PR and retry" >&2
				exit 1
			}
			[ "$red" != "0" ] && echo "    ${red} failed check(s) so far — protection still decides"
			sleep "${PR_MERGE_INTERVAL:-5}"
		done
		# The REST endpoint handles the merge directly (gh's GraphQL
		# mutation refuses UNSTABLE — failing advisory checks — even
		# when branch protection allows the merge).
		gh api -X PUT "repos/leftcoastgames/$repo/pulls/$pr_number/merge" \
			-f merge_method=rebase --jq '{merged: .merged, sha: .sha}'
		# the merged branch dies at merge, everywhere (#77): the remote
		# ref goes here, the local one at the end of the verb.
		git push "$gh_remote" --delete "$branch" >/dev/null 2>&1 \
			|| echo "    remote branch already gone — nothing to delete"
	else
		echo "ERROR: on main — name the branch whose PR to merge is not supported; run from the branch" >&2
		exit 1
	fi
	echo "==> syncing the gitea mirror"
	git fetch "$gh_remote" --prune
	git checkout main
	git pull --ff-only "$gh_remote" main
	# the gitea repos are pull mirrors (10m interval, since the mirror wave);
	# merge syncs immediately via the mirror-sync API — no local push needed.
	# The gitea url and owner are topology — they ride shared/gitea.env
	# (GITEA_URL, GITEA_USER), never this file.
	if [ -f "$HOME/projects/shared/gitea.env" ]; then
		. "$HOME/projects/shared/gitea.env"
	fi
	if [ -z "${GITEA_URL:-}" ] || [ -z "${GITEA_USER:-}" ]; then
		echo "WARN: GITEA_URL/GITEA_USER unset (shared/gitea.env) — skipping the mirror-sync poke (the 10m pull catches up)"
	else
		curl -s -o /dev/null -X POST "$GITEA_URL/api/v1/repos/$GITEA_USER/$repo/mirror-sync" \
			-H "Authorization: token $(cat "$HOME/projects/shared/gitea-token")" \
			|| echo "WARN: the gitea mirror-sync call failed (the 10m pull will catch up)"
	fi
	# branch tracking: main tracks origin/main only if origin still exists
	# (mirror repos are pull-only, so the remote is cosmetic now)
	git branch --set-upstream-to="$gh_remote/main" main 2>/dev/null || true
	git branch -D "$branch" 2>/dev/null || true
	echo "==> merged: github main + gitea mirror synced; branch deleted everywhere"
	;;
*)
	echo "usage: pr.sh start <issue#> | create | status | merge   (run from the repo)" >&2
	exit 1
	;;
esac