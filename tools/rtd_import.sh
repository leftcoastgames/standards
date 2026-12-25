#!/usr/bin/env bash
# rtd_import.sh — the fleet's ReadTheDocs verb (#44): list, import, build, badge.
#
#   rtd_import.sh list              validate the token; list the account's projects
#   rtd_import.sh import <repo>     create the project if missing + sync versions
#   rtd_import.sh build <repo> [v]  trigger a build of version v (default
#                                   latest; that version needs .readthedocs.yaml)
#   rtd_import.sh badge <repo>      print the badge markdown with the real slug
#
# The token rides ~/projects/shared/rtd-token (chmod 600 — §5 secret law);
# override the path with RTD_TOKEN_FILE. The token is never echoed. API:
# https://readthedocs.org/api/v3/, Authorization: Token <t>. Slugs are
# account-scoped and may differ from the repo name — the API's slug is
# authoritative and every verb prints it.
set -euo pipefail

API="https://readthedocs.org/api/v3"
TOKEN_FILE="${RTD_TOKEN_FILE:-$HOME/projects/shared/rtd-token}"

# Die with a message on stderr.
die() { echo "ERROR: $1" >&2; exit 1; }

# Load the token file; never print it; enforce the 600 mode.
load_token() {
	[ -f "$TOKEN_FILE" ] || die "no token at $TOKEN_FILE — create one at readthedocs.org/accounts/tokens/"
	[ "$(stat -c %a "$TOKEN_FILE")" = "600" ] \
		|| die "$TOKEN_FILE is mode $(stat -c %a "$TOKEN_FILE") — chmod 600 (§5)"
	cat "$TOKEN_FILE" | tr -d '[:space:]'
}

# One curl call with the auth header; fails loudly on HTTP errors.
api() {
	local t
	t="$(load_token)"
	curl -sf -H "Authorization: Token $t" "$@"
}

# One POST with the auth header; the body surfaces on non-2xx (#103).
api_post() {
	local t
	t="$(load_token)"
	curl -sS -X POST -H "Authorization: Token $t" "$@"
}

# find_slug <repo> — the slug whose project name matches the repo, empty when not imported; limit=100 (the fleet sorts past page one).
find_slug() {
	local repo="$1"
	api "$API/projects/?limit=100" | python3 -c '
import json, sys
data = json.load(sys.stdin)
for p in data.get("results", []):
    if p.get("name") == sys.argv[1]:
        print(p["slug"])
        break
' "$repo" || true
}

# List the account's projects — the token-validation verb.
cmd_list() {
	api "$API/projects/?limit=100" | python3 -c '
import json, sys
data = json.load(sys.stdin)
print("count:", data.get("count", 0))
for p in data.get("results", []):
    slug = p["slug"]
    name = p["name"]
    print(f"{slug:34} {name}")'
}

# One create call; the body carries the API's error text on failure.
api_create() {
	local t
	t="$(load_token)"
	curl -sS -H "Authorization: Token $t" "$@"
}

# Create the project if missing, then sync versions from the default branch.
cmd_import() {
	local repo="$1" slug body code
	slug="$(find_slug "$repo")"
	if [ -z "$slug" ]; then
		body="$(api_create -w '\n%{http_code}' -X POST -H "Content-Type: application/json" \
			-d "{\"name\": \"$repo\", \"language\": \"en\", \"default_branch\": \"main\", \"repository\": {\"type\": \"git\", \"url\": \"https://github.com/leftcoastgames/$repo\"}}" \
			"$API/projects/")"
		code="${body##*$'\n'}"
		body="${body%$'\n'*}"
		if [ "$code" = "201" ]; then
			slug="$(printf '%s' "$body" | python3 -c 'import json, sys; print(json.load(sys.stdin)["slug"])')"
			echo "==> created $repo (slug: $slug)"
		else
			die "creation failed for $repo (HTTP $code): $body — readthedocs slugs are a global namespace and derive from the name; if it is taken, import via the web UI with a custom slug (e.g. ${repo}-lcg) and this tool will find it by name"
		fi
	else
		echo "==> $repo already imported (slug: $slug)"
	fi
	body="$(api_post -w '\n%{http_code}' "$API/projects/$slug/sync-versions/")"
	code="${body##*$'\n'}"
	case "$code" in
		20*) echo "==> versions synced from main" ;;
		*) echo "WARN: the versions sync failed (HTTP $code): ${body%$'\n'*} — trigger the first build from the web if latest is missing" ;;
	esac
	echo "badge it: tools/rtd_import.sh badge $repo"
}

# Trigger a build of version (default: latest); that version needs .readthedocs.yaml.
cmd_build() {
	local repo="$1" version="${2:-latest}" slug body code
	slug="$(find_slug "$repo")"
	[ -n "$slug" ] || die "$repo is not imported — run: rtd_import.sh import $repo"
	body="$(api_post -w '\n%{http_code}' "$API/projects/$slug/versions/$version/builds/")"
	code="${body##*$'\n'}"
	case "$code" in
		20*) echo "==> build triggered ($code): https://readthedocs.org/projects/$slug/builds/" ;;
		*) die "the build trigger failed for $slug version $version (HTTP $code): ${body%$'\n'*}" ;;
	esac
}

# Print the badge markdown using the slug the API assigned.
cmd_badge() {
	local repo="$1" slug
	slug="$(find_slug "$repo")"
	[ -n "$slug" ] || die "$repo is not imported — run: rtd_import.sh import $repo"
	echo "[![Documentation Status](https://readthedocs.org/projects/$slug/badge/?version=latest)](https://$slug.readthedocs.io/en/latest/)"
}

cmd="${1:-}"; shift || true
[ -n "$cmd" ] || die "usage: rtd_import.sh list | import <repo> | build <repo> | badge <repo>"
case "$cmd" in
	list) cmd_list ;;
	import) [ "${1:-}" ] || die "usage: rtd_import.sh import <repo>"; cmd_import "$1" ;;
	build) [ "${1:-}" ] || die "usage: rtd_import.sh build <repo> [version]"; cmd_build "$1" "${2:-latest}" ;;
	badge) [ "${1:-}" ] || die "usage: rtd_import.sh badge <repo>"; cmd_badge "$1" ;;
	*) die "usage: rtd_import.sh list | import <repo> | build <repo> | badge <repo>" ;;
esac