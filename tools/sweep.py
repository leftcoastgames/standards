#!/usr/bin/env python3
"""sweep.py — the fleet sweep verb: one issue per non-conforming repo.
Walks the projects tree and runs the four wave rules per repo, then dedupes.
The standards repo informs; the repos themselves fix (the compliance model).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

OWNER = "leftcoastgames"
WAVES = ("class", "readme", "comments", "lane")
SKIPS = {"standards", "shared"}
CATEGORIES = {"maintenance", "shipped", "in-development", "infrastructure", "experimental"}
KINDS = {"game", "library", "docs-only"}
LEGACY = {"game", "library", "docs-only", "infra"}
TITLES = {
    "class": "Set class: {category} and drop the mode line — the category taxonomy landed",
    "readme": "Bring the README to the hero law + stand up the docs site",
    "comments": "Bring every script under the extended comment-law audit",
    "lane": "Adopt the unified lane expression in ci.yml — verdicts hosted, the lab serves dispatch",
}
PREFIXES = {
    "class": "Set class:",
    "readme": "Bring the README to the hero law",
    "comments": "Bring every script under the extended comment-law audit",
    "lane": "Adopt the unified lane expression",
}
LABELS = {"class": "", "readme": "documentation", "comments": "", "lane": ""}
TOOLS = Path(__file__).resolve().parent


def class_findings(root: Path) -> list:
    """The wave-A rule: the two-token class line and no surviving mode line."""
    msgs: list = []
    inst = root / "docs" / "instructions.md"
    try:
        text = inst.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ["docs/instructions.md is missing — the class line lives there"]
    cls = ""
    for line in text.splitlines():
        if line.strip().lstrip("*").startswith("class:"):
            cls = line.split(":", 1)[1].strip()
            break
    if not cls:
        msgs.append("the class: line is missing")
    else:
        tokens = cls.split()
        if tokens[0] in CATEGORIES:
            if len(tokens) > 1 and tokens[1] not in KINDS:
                msgs.append(f"class kind '{tokens[1]}' is off the taxonomy")
        elif tokens[0] in LEGACY:
            msgs.append(f"'{tokens[0]}' is the legacy single-token class form")
        else:
            msgs.append(f"class '{cls}' is off the taxonomy")
    for line in text.splitlines():
        if re.match(r"^\**mode:", line.strip()):
            msgs.append("the mode: line survives — modes died with the taxonomy (#78)")
            break
    return msgs


LANE_DISPATCH = re.compile(
    r"github\.event_name\s*==\s*'workflow_dispatch'\s*&&\s*'self-hosted[^']*'"
    r"\s*\|\|\s*'ubuntu-[^']*'")


def lane_findings_text(text: str) -> list:
    """The lane rule over one ci.yml body: self-hosted only under dispatch."""
    msgs: list = []
    for line in text.splitlines():
        if not re.search(r"\b(runs-on|runner):\s*", line):
            continue
        value = line.split(":", 1)[1].strip()
        if "self-hosted" not in value:
            continue
        if LANE_DISPATCH.search(value):
            continue
        msgs.append(f"ci.yml: {value} — self-hosted must ride the unified dispatch"
                    " expression (the lane flip, standards#131)")
    return msgs


def lane_findings(root: Path) -> list:
    """The lane rule against the default branch's ci.yml, the checkout as fallback."""
    proc = subprocess.run(
        ["git", "-C", str(root), "show", "origin/main:.github/workflows/ci.yml"],
        capture_output=True, text=True)
    if proc.returncode == 0:
        return lane_findings_text(proc.stdout)
    ci = root / ".github" / "workflows" / "ci.yml"
    try:
        return lane_findings_text(ci.read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return ["no ci.yml on main to audit — every repo carries the check workflow"]


def run_wave(wave: str, root: Path):
    """(ok, report lines) for one wave rule against one repo."""
    if wave == "class":
        msgs = class_findings(root)
        return not msgs, msgs
    if wave == "lane":
        msgs = lane_findings(root)
        return not msgs, msgs
    if wave == "readme":
        proc = subprocess.run(
            [sys.executable, str(TOOLS / "readme_lint.py"), "--root", str(root), "--strict"],
            capture_output=True, text=True)
        lines = [l for l in (proc.stdout + proc.stderr).splitlines() if l.startswith("README.md:")]
        return proc.returncode == 0, lines
    proc = subprocess.run(
        [sys.executable, str(TOOLS / "comment_lint.py"), "--root", str(root)],
        capture_output=True, text=True)
    lines = (proc.stdout + proc.stderr).splitlines()
    return proc.returncode == 0, lines


def repos(projects: Path) -> list:
    """(path, name) for the sibling clones: the name rides the origin URL."""
    out: list = []
    for d in sorted(projects.iterdir()):
        if d.name in SKIPS or not (d / ".git").is_dir():
            continue
        out.append(d)
    return out

def repo_name(d: Path) -> str:
    """The remote repo name from the origin URL (redirect names work)."""
    out = subprocess.run(["git", "-C", str(d), "remote", "get-url", "origin"],
                         capture_output=True, text=True)
    url = out.stdout.strip()
    return url.rsplit("/", 1)[-1].removesuffix(".git") if url else d.name


def category_for(root: Path, repo: str) -> str:
    """The repo's category: the github topic first, the local class line second."""
    out = subprocess.run(["gh", "repo", "view", f"{OWNER}/{repo}", "--json",
                          "repositoryTopics", "--jq",
                          "[.repositoryTopics[].name] | join(\" \")"],
                         capture_output=True, text=True)
    for token in out.stdout.split():
        if token in CATEGORIES:
            return token
    for line in (root / "docs" / "instructions.md").read_text(
            encoding="utf-8", errors="replace").splitlines():
        if line.strip().lstrip("*").startswith("class:"):
            first = line.split(":", 1)[1].split()[0] if line.split(":", 1)[1].strip() else ""
            if first in CATEGORIES:
                return first
    return "unknown"


def gh_repo_exists(repo: str) -> bool:
    """True when OWNER/<repo> exists on github."""
    out = subprocess.run(["gh", "repo", "view", f"{OWNER}/{repo}", "--json", "name"],
                         capture_output=True, text=True)
    return out.returncode == 0


def gh_issues(repo: str, state: str, prefix: str) -> list:
    """(number, title) for the repo's issues whose title starts with the prefix."""
    out = subprocess.run(["gh", "issue", "list", "-R", f"{OWNER}/{repo}", "--state", state,
                          "--json", "number,title", "--limit", "60"],
                         capture_output=True, text=True)
    if out.returncode != 0:
        return []
    hits: list = []
    for item in json.loads(out.stdout or "[]"):
        if item["title"].startswith(prefix):
            hits.append((item["number"], item["title"]))
    return hits


def gh_create(repo: str, title: str, body: str, label: str) -> str:
    """File the issue; returns the URL (empty on failure)."""
    args = ["gh", "issue", "create", "-R", f"{OWNER}/{repo}", "--title", title, "--body", body]
    if label:
        args += ["--label", label]
    out = subprocess.run(args, capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ""


def body_for(wave: str, root: Path, lines: list, category: str) -> str:
    """The issue body for one wave: findings plus the fix steps."""
    if wave == "class":
        return (
            "## What & why\n\nThe fleet's category taxonomy landed"
            " (leftcoastgames/standards#78, ruled 2026-12-23): modes die, the `class:` line"
            " becomes two-token — `class: <category> [<kind>]` — and the verifier now warns"
            " on the legacy single-token form. This repo's category (the topic is already"
            f" applied): **{category}**.\n\n## Do\n\n- [ ] `docs/instructions.md`: drop the"
            " `mode:` line if present; set `class: " + category + "` plus your existing kind"
            " token if you carry one\n- [ ] `README.md`: the Status line becomes"
            f" `Status: {category} · <one-line state>`\n- [ ] run the repo's check verb green;"
            " PR via the flow\n\n## Why it matters\n\nThe verifier accepts both forms today"
            " (legacy warns); the strict flip lands once the fleet reports clean — this issue"
            " is the pressure (the compliance model).")
    if wave == "lane":
        finding_text = "\n".join(lines) or "the lane rule produced no detail"
        return (
            "## What & why\n\nThe lane flip (leftcoastgames/standards#131, ruled"
            " 2026-12-28) is law: every gating event (push, pull_request, tag,"
            " schedule) runs hosted, and only `workflow_dispatch` reaches the lab. The"
            " unified lane expression in `ci.yml` is the shape:\n\n```yaml\nruns-on:"
            " ${{ github.event_name == 'workflow_dispatch' && 'self-hosted' ||"
            " 'ubuntu-latest' }}\n```\n\nThe sweep's lane wave read this repo's default"
            " branch and found drift:\n\n```\n" + finding_text + "\n```\n\n## Do\n\n- [ ]"
            " every `runs-on:` and reusable-call `runner:` carrying self-hosted adopts"
            " the unified expression\n- [ ] no legacy mapping survives (`'pull_request'"
            " && 'ubuntu-latest'` or push-to-self-hosted)\n- [ ] run the repo's check"
            " verb green; PR via the flow\n\n## Done when\n\n- [ ]"
            " `python3 standards/tools/sweep.py --wave lane --dry-run` reports this"
            " repo clean")
    if wave == "readme":
        finding_text = "\n".join(lines) or "readme_lint produced no detail"
        return (
            "The fleet's README auditor (standards/tools/readme_lint.py) ran against this"
            " repo — the hero law (standards#43), the docs-site law (standards#44), and the"
            " disclosure law (standards#46). Findings:\n\n```\n" + finding_text + "\n```\n\n"
            "The shapes live in standards: `templates/README.md` (the hero block),"
            " `templates/readthedocs.yaml` + `templates/mkdocs.yml` (the docs-site scaffold"
            " — the readthedocs.org project import is the owner-side step), and the law text"
            " in AGENTS.md §5 + LAYOUT.md.\n\n## Done when\n\n- [ ]"
            " standards/tools/readme_lint.py --root <this repo> --strict exits 0\n- [ ] or:"
            " the `<!-- readme: stub(#N) -->` marker with a cited issue, for repos"
            " deliberately parked")
    summary = lines[0] if lines else "comment_lint produced no detail"
    capped = lines[1:16]
    tail = "" if len(lines) <= 16 else f"\n… and {len(lines) - 16} more — run `tools/comment_lint.py --root <repo>` for the full list."
    return (
        "## What\n\nThe comment law (AGENTS.md §2) is fleet-universal: every tracked script"
        " file — any language, any directory — rides its §2 skin under the comments family."
        " The standards-side auditor is `tools/comment_lint.py`"
        " (leftcoastgames/standards#90). This repo's run:\n\n```\n" + summary + "\n"
        + "\n".join(capped) + tail + "\n```\n\n## Conformance here\n\n- Fix the findings —"
        " phase by subsystem for large inventories; small scoped diffs, one concern per"
        " change; no mega-PR.\n- Keep the comments family stubbed citing this issue until"
        " the inventory is green, then flip `on`.\n\n## The rule of engagement\n\nThe"
        " auditor, not any scan, is the court. No new exemptions: only vendored third-party"
        " code is exempt, declared explicitly.")

def ensure_issue(wave: str, root: Path, repo: str, dry: bool) -> str:
    """Dedupe or file the wave's issue; returns the report cell."""
    ok, lines = run_wave(wave, root)
    if ok:
        return "clean"
    prefix = PREFIXES[wave]
    open_hits = gh_issues(repo, "open", prefix)
    if open_hits:
        return f"open #{open_hits[0][0]}"
    closed_hits = gh_issues(repo, "closed", prefix)
    category = category_for(root, repo)
    title = TITLES[wave].format(category=category)
    body = body_for(wave, root, lines, category)
    if closed_hits:
        body = (f"Re-filed: #{closed_hits[0][0]} closed while the repo still fails the"
                f" {wave} wave.\n\n" + body)
    if dry:
        return "re-filed (dry)" if closed_hits else "would file"
    url = gh_create(repo, title, body, LABELS[wave])
    if not url:
        return "file FAILED"
    return ("re-filed #" if closed_hits else "filed #") + url.rsplit("/", 1)[-1]


def main() -> int:
    """Run the sweep; report one line per repo; file or dedupe as asked."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--projects", default=str(Path.home() / "projects"),
                    help="the projects tree root (default: ~/projects)")
    ap.add_argument("--wave", choices=list(WAVES) + ["all"], default="all",
                    help="one wave or all (default: all)")
    ap.add_argument("--dry-run", action="store_true",
                    help="report and dedupe only — never file")
    args = ap.parse_args()
    waves = list(WAVES) if args.wave == "all" else [args.wave]
    roots = repos(Path(args.projects))
    counts = {"clean": 0, "open": 0, "filed": 0, "dry": 0, "failed": 0}
    print(f"sweep: {len(roots)} repos, waves: {', '.join(waves)}"
          f"{' (dry-run — nothing files)' if args.dry_run else ''}")
    for d in roots:
        name = repo_name(d)
        if not gh_repo_exists(name):
            print(f"  {name:<34} skipped — no {OWNER}/{name} repo on github")
            continue
        cells = []
        for wave in waves:
            state = ensure_issue(wave, d, name, args.dry_run)
            cells.append(f"{wave}: {state}")
            if state == "clean":
                counts["clean"] += 1
            elif state.startswith("open"):
                counts["open"] += 1
            elif state.startswith(("filed", "re-filed")):
                counts["filed"] += 1
            elif "FAILED" in state:
                counts["failed"] += 1
            else:
                counts["dry"] += 1
        print(f"  {name:<34} " + " · ".join(cells))
    print(f"sweep: {counts['clean']} clean cell(s), {counts['open']} deduped to an open"
          f" issue, {counts['filed']} filed, {counts['dry']} would-file, "
          f"{counts['failed']} FAILED")
    return 0


if __name__ == "__main__":
    sys.exit(main())