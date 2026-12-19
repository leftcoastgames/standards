#!/usr/bin/env bash
# protect.sh — universal branch protection (AGENTS.md §9: the PR flow is
# the only door into main).
#
#   github (the court): require a PR, enforce for admins, no force pushes.
#     Required status checks stay OFF until the homelab runner exists —
#     (the real check contexts are SET — see the homelab-CI issue for
#      the flip story; empty them temporarily if the runners are down).
#   gitea (the mirror): pushes to main whitelisted to the owner only
#     (the merge verb's ssh identity).
#
# The gitea token is read from shared/gitea-token (chmod 600) — it is
# never printed. The github side uses the logged-in gh (gh auth login).
set -euo pipefail

PROJECTS="${PROJECTS:-$(cd "$(dirname "$0")/../.." && pwd)}"
GITEA_API="${GITEA_API:-http://192.168.1.150:3000/api/v1}"
GITEA_TOKEN="$(cat "${GITEA_TOKEN_FILE:-$PROJECTS/shared/gitea-token}")"
GITEA_OWNER="${GITEA_OWNER:-ssjmarx}"
GH_OWNER="${GH_OWNER:-leftcoastgames}"

REPOS=(standards)
for lane in active inactive speculative; do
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

	# ── gitea: the mirror — owner-whitelisted pushes to main ──
	# Idempotent: PATCH the existing protection, POST only when absent.
	proto_code="$(curl -s -o /dev/null -w '%{http_code}' \
		-X POST "$GITEA_API/repos/$GITEA_OWNER/$repo/branch_protections" \
		-H "Authorization: token $GITEA_TOKEN" \
		-H "Content-Type: application/json" \
		-d '{"branch_name":"main","enable_push":true,"enable_push_whitelist":true,"push_whitelist_usernames":["'"$GITEA_OWNER"'"],"whitelist_deploy_keys":false}')"
	case "$proto_code" in
		200|201) echo "    gitea: pushes whitelisted to $GITEA_OWNER" ;;
		*)
			patch_code="$(curl -s -o /dev/null -w '%{http_code}' \
				-X PATCH "$GITEA_API/repos/$GITEA_OWNER/$repo/branch_protections/main" \
				-H "Authorization: token $GITEA_TOKEN" \
				-H "Content-Type: application/json" \
				-d '{"enable_push":true,"enable_push_whitelist":true,"push_whitelist_usernames":["'"$GITEA_OWNER"'"],"whitelist_deploy_keys":false}')"
			case "$patch_code" in
				200|201) echo "    gitea: protection updated (owner-whitelist)" ;;
				*) echo "    gitea: FAILED (create $proto_code / patch $patch_code)" >&2 ;;
			esac
			;;
	esac
done

echo "protected ${#REPOS[@]} repos."
echo "required checks: per-repo — check (where a check job exists),"
echo "secrets / gitleaks, standards / conformance, flow / gate."