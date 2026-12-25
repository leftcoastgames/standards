#!/usr/bin/env bash
# protect.sh — universal branch protection (AGENTS.md §9: the PR flow is
# the only door into main).
#
#   github (the court): require a PR, enforce for admins, no force pushes.
#     Required status checks are read from the repo's latest successful
#     main run (#100): matrix repos report per-leg names, so the required
#     set is exactly what the jobs actually report. The fleet defaults
#     (check, secrets/gitleaks, standards/conformance, flow/gate) apply
#     when no run is found; empty them by hand if the runners are down.
#   The repo slug resolves from the folder's github remote — never the
#     folder name (#101: six fleet folders don't match their slugs).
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

REPOS=()
for d in "$PROJECTS"/*/; do
	[ -d "${d%/}/.git" ] && REPOS+=("${d%/}")
done

default_ctx='"check", "secrets / gitleaks", "standards / conformance", "flow / gate"'

for d in "${REPOS[@]}"; do
	folder="$(basename "$d")"
	# the slug rides the github remote — never the folder name (#101)
	remote="$(git -C "$d" remote -v | awk '$3 == "(fetch)" && $2 ~ /github\.com/ {print $2; exit}')"
	[ -n "$remote" ] || { echo "==> $folder: no github remote — skipped"; continue; }
	repo="${remote##*/}"; repo="${repo%.git}"
	echo "==> protecting $folder → $repo"

	# required contexts: what the latest successful main run reported (#100 — matrix legs never report plain check)
	ctx="$default_ctx"
	latest="$(gh api "repos/$GH_OWNER/$repo/actions/runs?branch=main&status=success&per_page=1" --jq '.workflow_runs[0].id' 2>/dev/null || true)"
	if [ -n "$latest" ]; then
		reported="$(gh api "repos/$GH_OWNER/$repo/actions/runs/$latest/jobs" --jq '[.jobs[] | select(.conclusion == "success") | .name | tojson] | join(",")' 2>/dev/null || true)"
		[ -n "$reported" ] && ctx="$reported"
	fi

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

	# ── gitea: nothing to protect (pull mirrors; only mirror-sync writes, bypassing protection; the verb pokes for immediacy) ──
done

echo "protected ${#REPOS[@]} repos."
echo "required checks: read from each repo's latest successful main run"
echo "(#100) — the fleet defaults cover any repo with no run yet."