#!/usr/bin/env bash
# protect.sh — universal branch protection (AGENTS.md §9: the PR flow is
# the only door into main).
#
#   github (the court): require a PR, enforce for admins, no force pushes.
#     Required status checks: the real contexts are SET (check where a
#     check job exists, secrets/gitleaks, standards/conformance, flow/gate;
#     empty them temporarily if the runners are down).
#   settings: delete_branch_on_merge=true — merged branches die at merge
#     on the github side too (#77); pr.sh deletes its own remote refs.
#   gitea (the private pull mirror): nothing to protect — mirrors are
#     read-only locally and only mirror-sync writes them (see #26).
#
# The github side uses the logged-in gh (gh auth login). The gitea token
# is not needed here anymore; pr.sh reads it for the mirror-sync poke.
set -euo pipefail

PROJECTS="${PROJECTS:-$(cd "$(dirname "$0")/../.." && pwd)}"
GH_OWNER="${GH_OWNER:-leftcoastgames}"

REPOS=(standards)
for lane in active inactive experimental speculative; do
	for d in "$PROJECTS/$lane"/*/; do
		[ -d "${d%/}/.git" ] && REPOS+=("$(basename "${d%/}")")
	done
done

for repo in "${REPOS[@]}"; do
	echo "==> protecting $repo"

	# required contexts: every repo now carries a check job (the docs
	# gate for the docs-only four, the stack gate elsewhere) plus the
	# three reusable workflows.
	case $repo in
		standards|crossroads|kotoralike|pixelgame|vector-swarm)
			ctx='"check", "secrets / gitleaks", "standards / conformance", "flow / gate"' ;;
		*)
			ctx='"check", "secrets / gitleaks", "standards / conformance", "flow / gate"' ;;
	esac

	# ── github: the court — require a PR, enforce for admins ──
	gh api -X PUT "repos/$GH_OWNER/$repo/branches/main/protection" \
		--input - <<EOF >/dev/null || echo "    github: FAILED (review the error above)"
{
  "required_status_checks": {"strict": false, "contexts": [$ctx]},
  "enforce_admins": true,
  "required_pull_request_reviews": null,
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false,
  "required_linear_history": true
}
EOF
	echo "    github: PR-only, admin-enforced, linear history"

	# ── settings: merged branches die at merge (#77) ──
	gh api -X PATCH "repos/$GH_OWNER/$repo" -f delete_branch_on_merge=true \
		>/dev/null 2>&1 || echo "    settings: FAILED to set delete_branch_on_merge"
	echo "    settings: delete_branch_on_merge=true"

	# ── gitea: nothing to protect ──
	# Since the mirror wave (#26) the gitea repos are PULL mirrors: they are
	# read-only locally, only mirror-sync writes them, and that write is a
	# system action that bypasses branch protection anyway. The verb pokes
	# mirror-sync for immediacy; the 10m pull catches up regardless.
done

echo "protected ${#REPOS[@]} repos."
echo "required checks: per-repo — check (where a check job exists),"
echo "secrets / gitleaks, standards / conformance, flow / gate."