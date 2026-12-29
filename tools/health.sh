#!/usr/bin/env bash
# health.sh — the projects-tree drift auditor.
#
# Walks every repo and reports conformance drift: the naming law, the
# remotes, the symlink chain, the hook path, the canonical dotfiles (as a
# subset — repo extensions are legal), the gitignore secret block, the
# class/mode lines, the docs set, the README license section, the baseline
# tag, the shared-config perms, the standards dotfile mirror, the
# map-generator copies, and the comment law (#90).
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

# say — print unless -q.
say() { [ "$QUIET" -eq 0 ] && echo "$*"; return 0; }
CUR=""
LASTHDR=""
# bad — record one failure under the current repo heading.
bad() {
        if [ "$LASTHDR" != "$CUR" ]; then echo "## $CUR"; LASTHDR="$CUR"; fi
        echo "  ✗ $*"; FAIL=1;
}
# ok — record one pass.
ok()  { say "  ✓ $*"; }
# warn — record an advisory finding.
warn() { say "  ~ $*"; }

# check_repo — run every drift check against one repo directory.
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

        # the remotes follow the folder (2026-12-20: origin = the github ssh primary; the gitea mirror rides its own remote by shape)
        local o g
        o="$(git -C "$d" remote get-url --push origin 2>/dev/null || true)"
        g="$(git -C "$d" remote get-url --push gitea 2>/dev/null || true)"
        case "$o" in
                *":leftcoastgames/$r.git") ok "origin (github) matches the folder" ;;
                *) bad "origin is not git@github.com:leftcoastgames/$r.git ($o)" ;;
        esac
        case "$g" in
                gitea:*) ok "gitea mirror remote present" ;;
                *) bad "the gitea mirror remote is missing (gitea:<owner>/$r.git)" ;;
        esac

        # the symlink chain + the hook path
        [ "$(readlink "$d/.clinerules" 2>/dev/null)" = "AGENTS.md" ] \
                && ok ".clinerules -> AGENTS.md" || bad ".clinerules must symlink AGENTS.md"
        [ "$(readlink "$d/AGENTS.md" 2>/dev/null)" = "../standards/AGENTS.md" ] \
                && ok "AGENTS.md -> ../standards/AGENTS.md" || bad "the AGENTS.md symlink is off"
        [ "$(git -C "$d" config core.hooksPath)" = "../standards/hooks" ] \
                && ok "hooksPath -> ../standards/hooks" || bad "hooksPath drift"

        # the canonical dotfiles: every template line must be present (appended extensions legal, missing ones not)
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
        grep -q '^nohup\.out$' "$d/.gitignore" 2>/dev/null \
                || bad ".gitignore lacks the nohup.out pattern"
        grep -q '^\*\.log$' "$d/.gitignore" 2>/dev/null \
                || bad ".gitignore lacks the *.log pattern"
        ok "gitignore secret block"

        # the deploy.example schema check (#28): valid JSON, placeholder-only, keys within the canonical union
        if [ -f "$d/deploy.local.example.json" ]; then
                ex_out="$(REPO="$r" CANON="$PROJECTS/standards/deploy/deploy.local.example.json" python3 - "$d/deploy.local.example.json" << 'PYEOF' 2>&1
import json, os, sys
try:
    ex = json.load(open(sys.argv[1]))
    canon = json.load(open(os.environ["CANON"]))["<repo-name>"]
except Exception as e:
    print(f"unparseable example json: {e}"); sys.exit(1)
bad = []
for k, v in ex.items():
    if k == "_comment": continue
    if k not in canon: bad.append(f"'{k}' is not in the canonical schema")
    s = str(v)
    real = ("192.168." in s or "dunaway.io" in s or "://192" in s
            or ("token" in k.lower() and "your-" not in s and "optional" not in s)
            or len(s) > 90)
    if real and k in ("butlerApiKey", "cfApiToken", "cfZoneId", "target", "host", "verifyUrl"):
        bad.append(f"'{k}' looks like a real value, not a placeholder")
print("; ".join(bad) if bad else "")
sys.exit(1 if bad else 0)
PYEOF
)"
                [ -z "$ex_out" ] && ok "deploy.local.example.json: schema-valid + placeholders only" \
                        || bad "deploy.local.example.json: $ex_out"
        fi

        # the generated-artifact ignores + the community files + the issue court
        [ -f "$d/.clineignore" ] && ok ".clineignore present" || bad "missing .clineignore"
        [ -f "$d/SECURITY.md" ] && ok "SECURITY.md present" || bad "missing SECURITY.md"
        [ -f "$d/.github/pull_request_template.md" ] && ok "PR template present" \
                || bad "missing .github/pull_request_template.md"
        [ -d "$d/.github/ISSUE_TEMPLATE" ] && ok "issue templates present" \
                || bad "missing .github/ISSUE_TEMPLATE"

        # the docs set + the class/mode lines
        local f
        for f in docs/instructions.md docs/dev_log.md docs/decisions.md; do
                [ -f "$d/$f" ] || bad "missing $f"
        done
        # the class line: two-token (category [kind]); legacy warns via the sweep
        cls="$(grep -m1 -E '^\**class:' "$d/docs/instructions.md" 2>/dev/null | tr -d '*' | sed -E 's/^class:[[:space:]]*//')"
        cat="${cls%% *}"; kind=""
        case "$cls" in *\ *) kind="${cls##* }" ;; esac
        case "$cat" in
                game|library|docs-only|infra)
                        warn "class: $cls is legacy — the sweep's issue tracks the two-token flip" ;;
                maintenance|shipped|in-development|infrastructure|experimental)
                        case "$kind" in
                                ''|game|library|docs-only) ok "class line ($cls)" ;;
                                *) bad "class kind '$kind' is off the taxonomy" ;;
                        esac ;;
                '') bad "docs/instructions.md lacks the class: line" ;;
                *) bad "class: '$cls' is off the taxonomy" ;;
        esac

        # the README license section
        grep -q '^## License' "$d/README.md" 2>/dev/null \
                && ok "README license section" || bad "README lacks a '## License' section"

        # the baseline tag
        git -C "$d" rev-parse -q --verify pre-standardization >/dev/null 2>&1 \
                && ok "pre-standardization tag" || bad "no pre-standardization tag"

        # the map-generator copies match the canonical md5s
        local canon=""
        case "$r" in
                blackjacko) canon="scripts/projectmap.ts projectmap.ts" ;;
                streamslop-digging-game|witchgame) canon="tools/build_project_map.py build_project_map.py" ;;
                chess-the-rts) canon="tools/projectmap.mjs projectmap_mjs.mjs" ;;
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

        # the godot-version watcher copy matches the canonical (#6)
        local watch_copy=""
        case "$r" in
                streamslop-digging-game|witchgame|chess-the-rts) watch_copy="tools/godot_watch.py" ;;
        esac
        if [ -n "$watch_copy" ]; then
                if cmp -s "$d/$watch_copy" "$PROJECTS/standards/$watch_copy"; then
                        ok "godot watcher matches the canonical"
                else
                        bad "godot watcher drifts from standards: $watch_copy"
                fi
        fi

        # ── the 2026-12-18 rulings wave: .vscode/settings.json ignored, never tracked ──
        grep -q '^\.vscode/settings\.json$' "$d/.gitignore" 2>/dev/null \
                || bad ".gitignore lacks the .vscode/settings.json pattern"
        if git -C "$d" ls-files --error-unmatch .vscode/settings.json >/dev/null 2>&1; then
                bad ".vscode/settings.json is tracked (machine-local)"
        else
                ok ".vscode settings untracked"
        fi

        # the update watcher
        if [ -f "$d/.github/dependabot.yml" ] \
                && grep -q 'github-actions' "$d/.github/dependabot.yml"; then
                ok "dependabot watches github-actions"
        else
                bad "missing .github/dependabot.yml (github-actions entry)"
        fi

        # the contributor stub
        [ -f "$d/CONTRIBUTING.md" ] && ok "CONTRIBUTING stub" \
                || bad "missing CONTRIBUTING.md"

        # the README credits section
        grep -q '^## Credits' "$d/README.md" 2>/dev/null \
                && ok "README credits section" \
                || bad "README lacks a '## Credits' section"

        # the README hero law (#43) — readme_lint advisory until the fleet is green
        if command -v python3 >/dev/null 2>&1; then
                readme_n="$(python3 "$PROJECTS/standards/tools/readme_lint.py" --root "$d" 2>&1 \
                        | grep -c '^README.md:' || true)"
                if [ "${readme_n:-0}" -gt 0 ]; then
                        warn "readme_lint: $readme_n finding(s) — the hero law is pending"
                else
                        ok "readme_lint: clean"
                fi
        fi

        # the stray-file audit (#67) — advisory until the fleet sweep lands clean
        if command -v python3 >/dev/null 2>&1; then
                stray_n="$(python3 "$PROJECTS/standards/tools/stray_audit.py" --root "$d" 2>&1 \
                        | grep -c '^  ' || true)"
                if [ "${stray_n:-0}" -gt 0 ]; then
                        warn "stray_audit: $stray_n committed accident(s)"
                else
                        ok "stray_audit: clean"
                fi
        fi

        # the comment law (#90) — advisory until the fleet sweep lands clean
        if command -v python3 >/dev/null 2>&1; then
                comment_n="$(python3 "$PROJECTS/standards/tools/comment_lint.py" --root "$d" 2>&1 \
                        | grep -c '^  ' || true)"
                if [ "${comment_n:-0}" -gt 0 ]; then
                        warn "comment_lint: $comment_n comment-law finding(s)"
                else
                        ok "comment_lint: clean"
                fi
        fi

        # the check verb is declared in the instructions
        if grep -q '## The check verb' "$d/docs/instructions.md" 2>/dev/null \
                || grep -qE 'npm run check|make check|/?tools/check\.sh' "$d/docs/instructions.md" 2>/dev/null; then
                ok "check verb declared"
        else
                bad "docs/instructions.md declares no check verb"
        fi

        # the roadmap law + the tracker stub + the flow wiring (2026-12-18)
        [ -f "$d/docs/ROADMAP.md" ] && ok "ROADMAP present" || bad "missing docs/ROADMAP.md"
        [ -f "$d/docs/current_plan.md" ] && ok "current_plan stub" \
                || bad "missing docs/current_plan.md (the stub)"
        if [ -f "$d/docs/current_plan.md" ]; then
                grep -q "leftcoastgames/$r/issues" "$d/docs/current_plan.md" \
                        && ok "stub points at the tracker" \
                        || bad "docs/current_plan.md does not point at this repo's tracker"
        fi
        if [ -f "$d/docs/ROADMAP.md" ]; then
                local h sec badline issue open
                for h in '## Now' '## Next' '## Later'; do
                        grep -q "^$h" "$d/docs/ROADMAP.md" || bad "docs/ROADMAP.md lacks the '$h' section"
                done
                badline=""
                if command -v gh >/dev/null 2>&1; then
                        sec="$(sed -n '/^## Now/,/^## Later/p' "$d/docs/ROADMAP.md" | grep -E '^- \[ \]')"
                        open="$(gh issue list -R "leftcoastgames/$r" --state open --limit 200 \
                                --json number --jq '.[].number' 2>/dev/null || true)"
                        while IFS= read -r line; do
                                [ -n "$line" ] || continue
                                issue="$(printf '%s\n' "$line" | grep -oE '#[0-9]+' | head -1 | tr -d '#')"
                                if [ -z "$issue" ] || ! printf '%s\n' "$open" | grep -qx "$issue"; then
                                        badline="$line"; break
                                fi
                        done <<< "$sec"
                        [ -z "$badline" ] && ok "roadmap: unchecked lines cite open issues" \
                                || bad "roadmap line without an open issue: $badline"
                else
                        warn "gh unavailable — roadmap issue refs unchecked"
                fi
        fi
        grep -q 'flow-check.yml' "$d/.github/workflows/ci.yml" 2>/dev/null \
                && ok "ci wires the flow gate" \
                || bad ".github/workflows/ci.yml does not call flow-check.yml"

        # the lane law (standards#134): self-hosted only rides the dispatch expression
        lane_ci="$(git -C "$d" show origin/main:.github/workflows/ci.yml 2>/dev/null \
                || cat "$d/.github/workflows/ci.yml" 2>/dev/null || true)"
        lane_hits="$(printf '%s\n' "$lane_ci" | grep -E '(runs-on|runner):' \
                | grep 'self-hosted' \
                | grep -v "github.event_name == 'workflow_dispatch' && 'self-hosted' || 'ubuntu-latest'" || true)"
        if [ -n "$lane_hits" ]; then
                bad "ci lane drift (self-hosted off the unified dispatch expression): $lane_hits"
        else
                ok "ci lane expression conforms"
        fi

        # the universal map + the gate manifest (2026-12-19): the map is required unless stubbed
        gates_line="$(grep -m1 -E '^\**gates:' "$d/docs/instructions.md" 2>/dev/null | tr -d '*' | sed -E 's/^gates:[[:space:]]*//')"
        map_stub=0
        case "$gates_line" in *"map stub"*) map_stub=1 ;; esac
        if [ "$map_stub" -eq 0 ]; then
                [ -f "$d/docs/PROJECT_MAP.md" ] && ok "PROJECT_MAP present" \
                        || bad "missing docs/PROJECT_MAP.md"
        else
                ok "PROJECT_MAP stubbed (map stub in the manifest)"
        fi
        gates_line="$(grep -m1 -E '^\**gates:' "$d/docs/instructions.md" 2>/dev/null | tr -d '*' | sed -E 's/^gates:[[:space:]]*//')"
        if [ -z "$gates_line" ]; then
                bad "missing the gates: manifest in docs/instructions.md"
        else
                gates_bad=""
                families=" "
                while IFS= read -r item; do
                        item="$(printf '%s' "$item" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
                        [ -n "$item" ] || continue
                        fam="${item%% *}"
                        case "$fam" in
                                tests|map|comments|a11y|credits) families="$families$fam " ;;
                                *) gates_bad="'$item' is not a gate family" ;;
                        esac
                        case "$item" in
                                "$fam on") ;;
                                *)
                                        if [[ "$item" =~ ^$fam\ stub\(#[0-9]+\)$ ]]; then
                                                stubissue="${item##*#}"; stubissue="${stubissue%%)*}"
                                                if command -v gh >/dev/null 2>&1; then
                                                        state="$(gh issue view "$stubissue" -R "leftcoastgames/$r" --json state --jq '.state | ascii_downcase' 2>/dev/null || echo unknown)"
                                                        [ "$state" = "open" ] || gates_bad="the '$fam' stub cites #$stubissue ($state) — reopen or hand-roll"
                                                fi
                                        else
                                                [ -n "$gates_bad" ] || gates_bad="'$item' — the state is on or stub(#N)"
                                        fi ;;
                        esac
                done <<GATES
$(printf '%s\n' "$gates_line" | tr ',' '\n')
GATES
                for fam in tests map comments a11y credits; do
                        case "$families" in
                                *" $fam "*) ;;
                                *) gates_bad="family '$fam' undeclared" ;;
                        esac
                done
                if [ -z "$gates_bad" ]; then
                        ok "gate manifest complete ($gates_line)"
                else
                        bad "gate manifest: $gates_bad"
                fi
        fi

        # no machine-generated junk tracked
        if git -C "$d" ls-files | grep -q '__pycache__'; then
                bad "tracked __pycache__ files"
        else
                ok "no tracked pycache"
        fi

        # the branch law: local branches are main, bare X.Y.Z, or kebab-case
        local br bn
        while IFS= read -r br; do
                bn="${br#refs/heads/}"
                case "$bn" in
                        main) ;;
                        [0-9].[0-9].[0-9]) ok "version branch: $bn" ;;
                        *[!a-z0-9.-]*) bad "branch name off the law: $bn" ;;
                        *) ok "branch law: $bn" ;;
                esac
        done < <(git -C "$d" for-each-ref --format='%(refname:short)' refs/heads)

        # the remote master leftovers (deleted locally; the push finishes it)
        for rm_ in origin github; do
                if git -C "$d" rev-parse -q --verify "$rm_/master" >/dev/null 2>&1; then
                        bad "$rm_/master still exists — delete at the push wave"
                fi
        done

        # version tags must be annotated (the law); pre-standards lightweight ones are grandfathered
        local t
        for t in $(git -C "$d" tag -l 'v*'); do
                [ "$(git -C "$d" cat-file -t "$t" 2>/dev/null)" = "tag" ] \
                        || warn "lightweight version tag (grandfathered): $t"
        done

        # godot repos: the engine identity + the gitattributes section
        if [ -f "$d/godot/project.godot" ]; then
                local gn
                gn="$(grep -m1 'config/name' "$d/godot/project.godot" | cut -d'"' -f2)"
                case "$gn" in
                        "$r") ok "godot identity: $gn" ;;
                        *) bad "godot config/name ($gn) does not match the repo name ($r)" ;;
                esac
                grep -q '^\*.tscn text' "$d/.gitattributes" 2>/dev/null \
                        && ok "gitattributes godot section" \
                        || bad ".gitattributes lacks the godot stack section"
        fi
}

# the tree is flat (2026-12-23): every repo sits at $PROJECTS, one level
# per repo — the same discovery protect.sh uses. standards is audited
# separately below; shared/ is not a repo.
say "# health: the projects tree"
for d in "$PROJECTS"/*/; do
        [ -d "$d" ] || continue
        case "$(basename "${d%/}")" in standards|shared) continue ;; esac
        [ -d "$d/.git" ] || continue
        check_repo "${d%/}"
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