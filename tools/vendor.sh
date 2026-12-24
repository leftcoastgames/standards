#!/usr/bin/env bash
# vendor.sh — the re-vendor verb: keep the fleet's tool copies current.
# Repos carry copies of the canonical standards tools because CI executes
# them on a lone checkout (symlinks would dangle) — and the copies drift.
#
#   vendor.sh [--check] [--all] [<repo> [tool...]]
#     <repo>      a path, or a sibling name under $VENDOR_PROJECTS
#     [tool...]   named tools are added or replaced (must exist in
#                 standards/tools); with no names, only the copies the
#                 repo already carries are refreshed — never adds
#     --check     report drift and exit 1 on any (with --all: fleet-wide)
#     --all       every fleet repo (standards, shared, docs skipped)
#
# Env: VENDOR_STANDARDS (the law repo root; default: this repo's parent
# chain) and VENDOR_PROJECTS (the fleet root; default: its parent).
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
standards_root="${VENDOR_STANDARDS:-$(dirname "$here")}"
projects_root="${VENDOR_PROJECTS:-$(dirname "$standards_root")}"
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

# copy <canonical> <copy> — bytes and mode travel together.
copy() {
  cp "$1" "$2" && chmod --reference="$1" "$2" && echo "copied $2"
}

# refresh <repo-dir> <tool> — add or replace one named tool; 2 = drift.
refresh() {
  local r="$1" t="$2" src dst
  src="$standards_root/tools/$t"
  if [ ! -f "$src" ]; then
    echo "ERROR: $t is not a canonical standards tool" >&2
    return 1
  fi
  mkdir -p "$r/tools"
  dst="$r/tools/$t"
  if [ ! -f "$dst" ]; then
    if [ "$check" -eq 1 ]; then return 0; fi
    if [ ${#tools[@]} -eq 0 ]; then return 0; fi
    copy "$src" "$dst"
    return 0
  fi
  if cmp -s "$src" "$dst"; then
    echo "current $dst"
    return 0
  fi
  if [ "$check" -eq 1 ]; then
    echo "drift $dst"
    return 2
  fi
  copy "$src" "$dst"
}

# repos_for_all — the fleet's clones; the sweep's skips apply.
repos_for_all() {
  local d n
  for d in "$projects_root"/*/; do
    n=$(basename "$d")
    if [ "$n" = "standards" ] || [ "$n" = "shared" ] || [ "$n" = "docs" ]; then
      continue
    fi
    if [ -d "$d/.git" ]; then
      printf '%s\n' "${d%/}"
    fi
  done
}

# resolve_repo <name-or-path> — the repo's absolute directory.
resolve_repo() {
  local r="$1"
  if [ -d "$r" ]; then
    (cd "$r" && pwd)
    return 0
  fi
  if [ -d "$projects_root/$r" ]; then
    printf '%s\n' "$projects_root/$r"
    return 0
  fi
  echo "ERROR: no repo at $r" >&2
  return 1
}

rc=0
if [ "$all" -eq 1 ]; then
  repos=$(repos_for_all)
else
  if [ -z "$repo" ]; then
    echo "usage: vendor.sh [--check] [--all] [<repo> [tool...]]" >&2
    exit 1
  fi
  repos=$(resolve_repo "$repo") || exit 1
fi

for r in $repos; do
  if [ ${#tools[@]} -gt 0 ]; then
    list=("${tools[@]}")
  else
    list=()
    if [ -d "$r/tools" ]; then
      for f in "$r"/tools/*; do
        if [ -f "$f" ]; then
          b=$(basename "$f")
          if [ -f "$standards_root/tools/$b" ]; then
            list+=("$b")
          fi
        fi
      done
    fi
  fi
  for t in ${list[@]+"${list[@]}"}; do
    out=$(refresh "$r" "$t") || rc=1
    if [ -n "$out" ]; then
      echo "$out"
    fi
  done
done

if [ "$check" -eq 1 ] && [ "$rc" -ne 0 ]; then
  echo "vendor.sh: drift found — run without --check to refresh" >&2
fi
exit "$rc"
