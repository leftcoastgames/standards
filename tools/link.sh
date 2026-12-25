#!/usr/bin/env bash
# link.sh — the fleet tools go single-source: copies become symlinks (#105).
# Repos link `tools/<tool>` at ../../standards/tools/<tool> — the AGENTS.md
# convention. CI resolves the links through the sibling-tools composite
# action, which sparse-clones standards' tools/ to the sibling path before
# a check job runs. The 2026-12-24 "never symlink" doctrine dies with the
# materialized sibling — copies were the worse failure mode (they drift).
#
#   link.sh [--check] [--all] [<repo> [tool...]]
#     <repo>      a path, or a sibling name under $LINK_PROJECTS
#     [tool...]   named tools are linked (must exist in standards/tools);
#                 with no names, every copy the repo carries is linked
#     --check     report copies that should be links, and links whose
#                 target is missing; exit 1 on any (with --all: fleet-wide)
#     --all       every fleet repo (standards, shared, docs skipped)
#
# Repo-specific tools with no canonical counterpart stay put (recon_lint,
# streamslop's attr_lint until it moves, the per-repo projectmap variants).
# Env: LINK_STANDARDS (the law repo root; default: this repo's parent
# chain) and LINK_PROJECTS (the fleet root; default: its parent).
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
standards_root="${LINK_STANDARDS:-$(dirname "$here")}"
projects_root="${LINK_PROJECTS:-$(dirname "$standards_root")}"
check=0
all=0
repo=""
tools=()

while [ $# -gt 0 ]; do
  case "$1" in
    --check) check=1 ;;
    --all) all=1 ;;
    -h|--help) grep -E '^#' "$0" | sed 's/^# \{0,1\}//' | tail -n +2; exit 0 ;;
    *)
      if [ -z "$repo" ]; then
        repo="$1"
      else
        tools+=("$1")
      fi ;;
  esac
  shift
done

# Print the usage text.
usage() { grep -E '^#' "$0" | sed 's/^# \{0,1\}//' | tail -n +2; }

if [ "$all" -eq 1 ]; then
  targets=()
  for d in "$projects_root"/*/; do
    n="$(basename "${d%/}")"
    case "$n" in standards|shared|docs) continue ;; esac
    [ -d "${d%/}/.git" ] && targets+=("${d%/}")
  done
else
  [ -n "$repo" ] || { usage; exit 1; }
  [ -d "$repo" ] || repo="$projects_root/$repo"
  [ -d "$repo" ] || { echo "ERROR: no such repo: $repo" >&2; exit 1; }
  targets=("$repo")
fi

drift=0
for r in "${targets[@]}"; do
  [ -d "$r/tools" ] || continue
  for f in "$r"/tools/*; do
    [ -e "$f" ] || [ -L "$f" ] || continue
    [ -L "$f" ] && continue
    name="$(basename "$f")"
    canonical="$standards_root/tools/$name"
    [ -f "$canonical" ] || continue          # repo-specific tools stay put
    if [ "$check" -eq 1 ]; then
      echo "copy (should be a link): $f"
      drift=1
    else
      want=1
      if [ "${#tools[@]}" -gt 0 ]; then
        want=0
        for t in "${tools[@]}"; do [ "$t" = "$name" ] && want=1; done
      fi
      if [ "$want" -eq 1 ]; then
        rm "$f"
        ln -s "$(realpath --relative-to="$(dirname "$f")" "$canonical")" "$f"
        echo "linked $f -> $(realpath --relative-to="$(dirname "$f")" "$canonical")"
      fi
    fi
  done
  for f in "$r"/tools/*; do
    [ -L "$f" ] || continue
    [ -e "$f" ] || { echo "dangling link: $f"; drift=1; }
  done
done

if [ "$check" -eq 1 ] && [ "$drift" -ne 0 ]; then
  exit 1
fi