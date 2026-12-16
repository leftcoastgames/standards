# deploy/deploy-lib.sh — the deploy ritual as a library.
#
# Repos source this from their own thin deploy.sh:
#   . "$(git rev-parse --show-toplevel)/../../standards/deploy/deploy-lib.sh"
#   config_get blackjacko target        # repo deploy.local.json → shared
#   announce && gitleaks_precheck && build && ship_rsync deploy/ "$TARGET" \
#     && verify_url "$URL" && cf_purge "$TOKEN" "$ZONE"
#
# Config resolution (first hit wins):
#   1. $REPO_ROOT/deploy.local.json           (git-ignored, per machine)
#   2. $PROJECTS_SHARED/deploy.local.json     (machine-shared, keyed by repo)
#      PROJECTS_SHARED defaults to ~/projects/shared
#
# Schema (shared file, keyed by repo name):
#   { "blackjacko": { "target": "...", "verifyUrl": "..." },
#     "space_vector": { "host": "...", "cfApiToken": "...", ... },
#     "cd50": { "itchUser": "...", "itchGame": "...", "butlerApiKey": "..." } }

set -euo pipefail

PROJECTS_SHARED="${PROJECTS_SHARED:-$HOME/projects/shared}"

# announce — the git rev + dirty state; the log deserves the truth.
announce() {
	local head dirty
	head="$(git rev-parse --short HEAD 2>/dev/null || echo unknown)"
	dirty="$(git status --porcelain 2>/dev/null || true)"
	echo "==> deploying ${head}${dirty:+ (dirty tree — deploying anyway; the log deserves the truth)}"
}

# config_get <repo> <key> — resolve a deploy value; fails loudly if absent.
config_get() {
	local repo="$1" key="$2" val=""
	for cfg in "./deploy.local.json" "$PROJECTS_SHARED/deploy.local.json"; do
		if [ -f "$cfg" ]; then
			val="$(jq -r --arg r "$repo" --arg k "$key" \
				'.[$r][$k] // empty' "$cfg" 2>/dev/null || true)"
			[ -n "$val" ] && { printf '%s' "$val"; return 0; }
		fi
	done
	echo "ERROR: no config for $repo.$key — fill deploy.local.json (see deploy.local.example.json)" >&2
	return 1
}

# gitleaks_precheck — no secrets ship, ever.
gitleaks_precheck() {
	if command -v gitleaks >/dev/null 2>&1; then
		echo "==> gitleaks: scanning for leaks before shipping"
		gitleaks detect --no-banner --redact -v || {
			echo "ERROR: gitleaks found leaks — fix, rotate, scrub before deploying." >&2
			return 1
		}
	else
		echo "    (gitleaks not installed — install it; the pre-commit hook and CI also guard this)" >&2
	fi
}

# ship_rsync <local-dir/> <target> — mirror a staged dir to the server.
ship_rsync() {
	local dir="$1" target="$2"
	rsync -av --delete --exclude '.*' "$dir" "$target"
}

# verify_url <url> — the public edge must answer.
verify_url() {
	local url="$1" code
	code="$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "$url" || true)"
	echo "    verify: $url returned ${code:-?} — check the page on the device you test with."
	[ "${code:-000}" = "200" ]
}

# cf_purge <token> <zone> — purge the edge after a deploy (optional keys).
cf_purge() {
	local token="$1" zone="$2" out
	[ -z "$token" ] || [ -z "$zone" ] && return 0
	echo "==> purging the Cloudflare edge cache (zone $zone)"
	out="$(curl -s --max-time 20 -X POST \
		"https://api.cloudflare.com/client/v4/zones/$zone/purge_cache" \
		-H "Authorization: Bearer $token" \
		-H "Content-Type: application/json" \
		--data '{"purge_everything":true}' || true)"
	case "$out" in
		*'"success":true'*) echo "    purged" ;;
		*) echo "    WARN: purge did not report success" >&2 ;;
	esac
}

# config_get_opt <repo> <key> — like config_get, but empty + silent when
# absent. For optional keys (e.g. verifyUrl); required keys use config_get.
config_get_opt() {
	local repo="$1" key="$2" val=""
	for cfg in "./deploy.local.json" "$PROJECTS_SHARED/deploy.local.json"; do
		if [ -f "$cfg" ]; then
			val="$(jq -r --arg r "$repo" --arg k "$key" \
				'.[$r][$k] // empty' "$cfg" 2>/dev/null || true)"
			[ -n "$val" ] && { printf '%s' "$val"; return 0; }
		fi
	done
	return 0
}

# itch_push <repo> <local-dir> <channel> — butler ships the build to itch.io.
# itchUser/itchGame/butlerApiKey resolve via config_get; the api key lives
# in the SHARED config only — never in a repo.
itch_push() {
	local repo="$1" dir="$2" channel="$3"
	local user game key
	user="$(config_get "$repo" itchUser)"
	game="$(config_get "$repo" itchGame)"
	key="$(config_get "$repo" butlerApiKey)"
	BUTLER_API_KEY="$key" butler push "$dir" "$user/$game:$channel"
	echo "    shipped to $user/$game:$channel"
}
