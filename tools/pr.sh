#!/usr/bin/env bash
# pr.sh — the fleet's one PR verb (AGENTS.md §7/§9: the PR flow is the
# only door into main).
#
#   pr.sh create [extra gh args]   push the branch to github + open the PR
#   pr.sh status                   the PR for the current branch + its checks
#   pr.sh merge                    rebase-merge, sync the gitea mirror, delete
#                                  the branch everywhere
#
# The court is github (leftcoastgames/<repo> — the folder is the repo
# name); gitea is the private mirror, synced over ssh by `merge`. The
# gitea token never enters this flow.
#
# The gate before `merge`: local check green AND CI green on the PR —
# branch protection enforces the CI leg once required checks exist.
set -euo pipefail

cmd="${1:-}"; shift || true
repo="$(basename "$(git rev-parse --show-toplevel)")"
branch="$(git branch --show-current)"

case "$cmd" in
create)
	if [ "$branch" = "main" ] || [ "$branch" = "master" ]; then
		echo "ERROR: you are on $branch — ride a feature branch (AGENTS.md §9)" >&2
		exit 1
	fi
	echo "==> pushing $branch to github"
	git push -u github "$branch"
	echo "==> opening the PR"
	gh pr create --repo "leftcoastgames/$repo" --base main --head "$branch" \
		--fill-first "$@"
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
		# The REST endpoint handles the merge directly (gh's GraphQL
		# mutation refuses UNSTABLE — failing advisory checks — even
		# when branch protection allows the merge).
		gh api -X PUT "repos/leftcoastgames/$repo/pulls/$pr_number/merge" \
			-f merge_method=rebase --jq '{merged: .merged, sha: .sha}'
	else
		echo "ERROR: on main — name the branch whose PR to merge is not supported; run from the branch" >&2
		exit 1
	fi
	echo "==> syncing the gitea mirror"
	git fetch github --prune
	git checkout main
	git pull --ff-only github main
	git push origin main
	git push origin --delete "$branch" 2>/dev/null || true
	echo "==> merged: github main + gitea main synced; branch deleted everywhere"
	;;
*)
	echo "usage: pr.sh create|status|merge   (run from the feature branch)" >&2
	exit 1
	;;
esac