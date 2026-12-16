#!/usr/bin/env bash
# health.sh — the projects-tree drift auditor.
#
# Walks every repo and reports conformance drift: the naming law, the
# remotes, the symlink chain, the hook path, the canonical dotfiles (as a
# subset — repo extensions are legal), the gitignore secret block, the
# class/mode lines, the docs set, the README license section, the baseline
# tag, the shared-config perms, the standards dotfile mirror, and the
# map-generator copies.
#
#   standards/tools/health.sh          # full report
#   standards/tools/health.sh -q       # failures only
#
# Exit 0 = the whole tree is healthy; 1 = drift found.

set -u
PROJECTS="${PROJECTS:-$(cd "$(dirname "$0")/../.." && pwd)}"
QUIET=0
[ "${1:-}" = "-q" ] && QUIET=1
FAIL=0

say() { [ "$QUIET" -eq 0 ] && echo "$*"; return 0; }
CUR=""
LASTHDR=""
bad() {
	if [ "$LASTHDR" != "$CUR" ]; then echo "## $CUR"; LASTHDR="$CUR"; fi
	echo "  ✗ $*"; FAIL=1;
}
ok()  { say "  ✓ $*"; }

check_repo() {
	local d="$1" r
	r="$(basename "$d")"
	CUR="$r"
	say "## $r"
	[ -d "$d/.git" ] || { bad "not a git repo"; return; }

	# the naming law: lowercase kebab-case
	case "$r" in
		*[!a-z0-9-]*) bad "folder name violates the kebab-case law: $r" ;;
		*) ok "naming: $r" ;;
	esac

	# the remotes follow the folder
	local o g
	o="$(git -C "$d" remote get-url --push origin 2>/dev/null || true)"
	g="$(git -C "$d" remote get-url --push github 2>/dev/null || true)"
	case "$o" in
		*"ssjmarx/$r.git") ok "origin (gitea) matches the folder" ;;
		*) bad "origin is not gitea:ssjmarx/$r.git ($o)" ;;
	esac
	case "$g" in
		*":leftcoastgames/$r.git") ok "github matches the folder" ;;
		*) bad "github is not leftcoastgames/$r.git ($g)" ;;
	esac

	# the symlink chain + the hook path
	[ "$(readlink "$d/.clinerules" 2>/dev/null)" = "AGENTS.md" ] \
		&& ok ".clinerules -> AGENTS.md" || bad ".clinerules must symlink AGENTS.md"
	[ "$(readlink "$d/AGENTS.md" 2>/dev/null)" = "../../standards/AGENTS.md" ] \
		&& ok "AGENTS.md -> ../../standards/AGENTS.md" || bad "the AGENTS.md symlink is off"
	[ "$(git -C "$d" config core.hooksPath)" = "../../standards/hooks" ] \
		&& ok "hooksPath -> ../../standards/hooks" || bad "hooksPath drift"

	# the canonical dotfiles: every template line must be present
	# (appended repo extensions are legal; missing template lines are not)
	local t line
	for t in editorconfig gitattributes; do
		while IFS= read -r line; do
			[ -n "$line" ] || continue
			grep -qxF "$line" "$d/.$t" 2>/dev/null || bad ".$t is missing a template line: $line"
		done < "$PROJECTS/standards/templates/$t"
	done
	say "  ✓ dotfiles carry the template lines (editorconfig, gitattributes)"

	# the gitignore secret block
	grep -qE '^\.env$' "$d/.gitignore" 2>/dev/null \
		|| bad ".gitignore lacks the .env pattern"
	grep -q 'deploy.local.json' "$d/.gitignore" 2>/dev/null \
		|| bad ".gitignore lacks the deploy.local.json pattern"
	ok "gitignore secret block"

	# the docs set + the class/mode lines
	local f
	for f in docs/instructions.md docs/current_plan.md docs/dev_log.md docs/decisions.md; do
		[ -f "$d/$f" ] || bad "missing $f"
	done
	grep -qm1 -E '^class:' "$d/docs/instructions.md" >/dev/null 2>&1 \
		&& ok "class line" || bad "docs/instructions.md lacks the class: line"
	grep -qm1 -E '\**mode:' "$d/docs/instructions.md" >/dev/null 2>&1 \
		&& ok "mode line" || bad "docs/instructions.md lacks the mode: line"

	# the README license section
	grep -q '^## License' "$d/README.md" 2>/dev/null \
		&& ok "README license section" || bad "README lacks a '## License' section"

	# the baseline tag
	git -C "$d" rev-parse -q --verify pre-standardization >/dev/null 2>&1 \
		&& ok "pre-standardization tag" || bad "no pre-standardization tag"

	# the map-generator copies match the canonical md5s
	local canon=""
	case "$r" in
		blackjacko|kon-kon) canon="scripts/projectmap.ts projectmap.ts" ;;
		streamslop-digging-game|witchgame) canon="tools/build_project_map.py build_project_map.py" ;;
		sand-game-with-n-body-gravity) canon="tools/projectmap.py projectmap_rs.py" ;;
	esac
	if [ -n "$canon" ]; then
		local copy want
		copy="${canon%% *}"; want="$PROJECTS/standards/tools/${canon#* }"
		if cmp -s "$d/$copy" "$want"; then
			ok "map generator matches the canonical ($copy)"
		else
			bad "map generator drifts from standards/tools: $copy"
		fi
	fi
}

say "# health: the projects tree"
for lane in active inactive speculative; do
	for d in "$PROJECTS/$lane"/*/; do
		[ -d "$d" ] || continue
		check_repo "${d%/}"
	done
done

# the standards repo: its dotfiles mirror the templates exactly
say "## standards"
for t in editorconfig gitignore gitattributes; do
	cmp -s "$PROJECTS/standards/templates/$t" "$PROJECTS/standards/.$t" \
		&& ok "templates/$t == .$t" || bad "templates/$t drifts from .$t"
done

# the machine-shared secrets keep the 600 mode
say "## shared/"
for f in deploy.local.json .env; do
	p="$PROJECTS/shared/$f"
	if [ ! -f "$p" ]; then bad "shared/$f missing"; continue; fi
	[ "$(stat -c %a "$p")" = "600" ] && ok "shared/$f is 600" \
		|| bad "shared/$f is mode $(stat -c %a "$p") — chmod 600"
done

say ""
if [ "$FAIL" -eq 0 ]; then
	echo "health: CLEAN — the whole tree conforms."
	exit 0
fi
echo "health: DRIFT FOUND (see ✗ above)."
exit 1