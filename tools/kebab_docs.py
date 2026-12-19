#!/usr/bin/env python3
"""kebab_docs.py — rename non-kebab-case doc files and rewrite the
[[wikilinks]] pointing at them (the display text survives as a piped
alias). One-shot migration tool — the kotoralike design sections,
2026-12-18. Run from the repo root:

    python3 tools/kebab_docs.py --root docs

The rename rule (LAYOUT.md naming law): every run of non-kebab
characters folds to a single hyphen, lowercased; the extension survives
lowercased. Wikilinks of the form [[Name]], [[Name#section]] and
[[Name#section|alias]] are rewritten to the new name; a link with no
alias gains one so the prose display survives. Idempotent: a second run
finds nothing to do. Only .md/.txt documents are renamed.
"""
import argparse
import re
import sys
from pathlib import Path

DOC_SUFFIXES = {".md", ".txt"}
KEBAB = re.compile(r"[^A-Za-z0-9]+")

# The canonical memory set never renames — LAYOUT.md fixes these names,
# underscores included (dev_log.md stays dev_log.md). The set mirrors
# markdown_lint.py's (the law files, the entry points, the template
# mirrors — AGENTS.md and LAYOUT.md included).
CANONICAL = {
    "instructions.md", "current_plan.md", "dev_log.md", "decisions.md",
    "ROADMAP.md", "PROJECT_MAP.md", "README.md", "LICENSE.md",
    "agents.md", "layout.md", "security.md", "contributing.md",
    "code_of_conduct.md", "usage.md", "project-status.md",
    "pull_request_template.md", "attribution-template.md",
    "current_plan-stub.md", "dev_log-stub.md", "decisions-stub.md",
    "instructions-archive.md",
}


def kebab_name(name: str) -> str:
    p = Path(name)
    new = re.sub(KEBAB, "-", p.stem).strip("-").lower()
    return new + p.suffix.lower()


def should_rename(name: str) -> bool:
    return name not in CANONICAL and name.lower() not in CANONICAL and kebab_name(name) != name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="docs")
    args = ap.parse_args()
    root = Path(args.root)
    if not root.is_dir():
        sys.exit(f"no such dir: {root}")

    mapping = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix.lower() in DOC_SUFFIXES and should_rename(p.name):
            mapping[p.stem] = kebab_name(p.stem)

    link = re.compile(r"\[\[([^\]#|]+)(#[^\]|]*)?(\|[^\]]*)?\]\]")

    def rewrite(m):
        target, anchor, alias = m.group(1).strip(), m.group(2) or "", m.group(3) or ""
        new_target = mapping.get(target) or mapping.get(target.lower())
        if not new_target:
            return m.group(0)
        if alias:
            return f"[[{new_target}{anchor}{alias}]]"
        return f"[[{new_target}{anchor}|{target}]]"

    rewritten = 0
    for p in sorted(root.rglob("*.md")):
        text = p.read_text(encoding="utf-8")
        new_text = link.sub(rewrite, text)
        if new_text != text:
            p.write_text(new_text, encoding="utf-8")
            rewritten += 1

    renamed = 0
    for p in sorted(root.rglob("*"), reverse=True):
        if p.is_file() and p.suffix.lower() in DOC_SUFFIXES and should_rename(p.name):
            p.rename(p.with_name(kebab_name(p.name)))
            renamed += 1

    print(f"renamed {renamed} files, rewrote links in {rewritten} files")
    for old, new in sorted(mapping.items()):
        print(f"  {old} -> {new}")


if __name__ == "__main__":
    main()