#!/usr/bin/env bash
# release.sh — the fleet's release helper: tag at release, never by memory.
#
#   release.sh plan                 the dry view: branch, manifest, version,
#                                   the tag it would cut, existing tags, CI?
#   release.sh cut [-m <message>]   verify, then annotated tag + push + the
#                                   GitHub release (skipped when release.yml
#                                   owns releases — the c16 ruling)
#   release.sh verify <vX.Y.Z>      the post-cut check: annotated tag exists
#                                   and its commit's manifest agrees
#
# Manifest discovery (first match wins): package.json, pyproject.toml,
# Cargo.toml. The tag is v<version> and must agree with the manifest (§9).
# Refuses a dirty tree, a non-main branch, and any existing v<version>.
# Python release notes link the PyPI entry (#45).
set -euo pipefail

# Die with a message on stderr.
die() { echo "ERROR: $1" >&2; exit 1; }

# Find the manifest file (package.json | pyproject.toml | Cargo.toml).
manifest_file() {
	for f in package.json pyproject.toml Cargo.toml; do
		[ -f "$f" ] && { printf '%s' "$f"; return 0; }
	done
	return 1
}

# Read the package version from manifest content on stdin, per manifest type.
read_version_stdin() {
	case "$1" in
		package.json) sed -n 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -1 ;;
		pyproject.toml) sed -n 's/^version[[:space:]]*=[[:space:]]*"\([^"]*\)".*/\1/p' | head -1 ;;
		Cargo.toml) sed -n 's/^version[[:space:]]*=[[:space:]]*"\([^"]*\)".*/\1/p' | head -1 ;;
	esac
}

# Read the package name from the manifest file.
read_name() {
	case "$1" in
		package.json) sed -n 's/.*"name"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$1" | head -1 ;;
		pyproject.toml) sed -n 's/^name[[:space:]]*=[[:space:]]*"\([^"]*\)".*/\1/p' "$1" | head -1 ;;
		Cargo.toml) sed -n 's/^name[[:space:]]*=[[:space:]]*"\([^"]*\)".*/\1/p' "$1" | head -1 ;;
	esac
}

# True when a workflow releases on v* tag pushes (c16: CI-driven releases).
ci_drives_releases() {
	[ -d .github/workflows ] || return 1
	grep -l 'tags:' .github/workflows/*.yml 2>/dev/null \
		| xargs -r grep -l 'v\*' 2>/dev/null | head -1 | grep -q .
}

# Generate release notes into $1 (the PyPI link rides python manifests).
gen_notes() {
	local notes="$1" ver="$2" name="$3" manifest="$4"
	{
		echo "Release $ver."
		if [ "$manifest" = "pyproject.toml" ] && [ -n "$name" ]; then
			echo ""
			echo "PyPI: https://pypi.org/project/$name/"
		fi
	} > "$notes"
}

cmd="${1:-plan}"; shift || true
# the slug rides the github remote — never the folder name (#101)
remote="$(git remote -v | awk '$3 == "(fetch)" && $2 ~ /github\.com/ {print $2; exit}')"
[ -n "$remote" ] || die "no github.com remote found — the repo slug cannot be resolved"
repo="${remote##*/}"; repo="${repo%.git}"
branch="$(git branch --show-current)"
manifest="$(manifest_file)" || die "no manifest found (package.json | pyproject.toml | Cargo.toml)"

case "$cmd" in
	plan)
		version="$(read_version_stdin "$manifest" < "$manifest")"
		[ -n "$version" ] || die "cannot read the version from $manifest"
		tag="v$version"
		echo "repo:       $repo"
		echo "branch:     $branch"
		echo "manifest:   $manifest @ $version"
		echo "tag:        $tag (annotated)"
		if git rev-parse -q --verify "refs/tags/$tag" >/dev/null; then
			echo "local tag:  EXISTS — cut refuses"
		else
			echo "local tag:  free"
		fi
		if git ls-remote --tags origin "refs/tags/$tag" 2>/dev/null | grep -q .; then
			echo "remote tag: EXISTS — cut refuses"
		else
			echo "remote tag: free"
		fi
		if ci_drives_releases; then
			echo "release:    CI-driven — a workflow releases on v* tags; the helper stops after the push"
		else
			echo "release:    gh release create --verify-tag — the helper owns it"
		fi
		[ "$branch" = "main" ] || echo "WARN:       not on main — cut refuses (§9: tags are cut on main)"
		;;
	cut)
		[ "$branch" = "main" ] || die "tags are cut on main (§9) — you are on $branch"
		[ -z "$(git status --porcelain)" ] || die "dirty tree — commit or stash first"
		version="$(read_version_stdin "$manifest" < "$manifest")"
		[ -n "$version" ] || die "cannot read the version from $manifest"
		tag="v$version"
		git rev-parse -q --verify "refs/tags/$tag" >/dev/null && die "$tag exists locally"
		git ls-remote --tags origin "refs/tags/$tag" 2>/dev/null | grep -q . && die "$tag exists on origin"
		msg="Release $version"
		if [ "${1:-}" = "-m" ]; then msg="${2:-$msg}"; fi
		git tag -a "$tag" -m "$msg"
		git push origin "refs/tags/$tag"
		echo "==> tagged $tag and pushed"
		if ci_drives_releases; then
			echo "==> the release is CI-driven — release.yml takes it from here"
		else
			notes="$(mktemp)"
			trap 'rm -f "$notes"' EXIT
			gen_notes "$notes" "$version" "$(read_name "$manifest")" "$manifest"
			gh release create "$tag" --verify-tag --title "$repo $tag" --notes-file "$notes"
			echo "==> release created"
		fi
		;;
	verify)
		want="${1:-}"
		[ -n "$want" ] || die "usage: release.sh verify <vX.Y.Z>"
		git rev-parse -q --verify "refs/tags/$want" >/dev/null || die "$want does not exist locally"
		[ "$(git cat-file -t "$want")" = "tag" ] || die "$want is not annotated (§9)"
		tagged_version="$(git show "$want^{commit}:$manifest" | read_version_stdin "$manifest")"
		[ "$tagged_version" = "${want#v}" ] \
			|| die "$want's commit carries version '$tagged_version' — tag and manifest disagree"
		echo "OK: $want is annotated and agrees with $manifest ($tagged_version)"
		;;
	*)
		echo "usage: release.sh plan | cut [-m <message>] | verify <vX.Y.Z>" >&2
		exit 1
		;;
esac