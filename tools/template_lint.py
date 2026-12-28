#!/usr/bin/env python3
"""template_lint.py — the template-conformance law (the canon blocks).
Every repo mirrors the templates verbatim, and README carries the shape.
Comment blocks are slots, placeholders are variables, all else anchors; the H2 set is exact.
"""
import re
import sys
from pathlib import Path

WHOLE = ("SECURITY.md", "CONTRIBUTING.md")


def parse_segments(text):
    """(anchors, sections) — comment blocks are slots; plain lines anchor."""
    anchors = []
    sections = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if "<!--" in line:
            while i < len(lines) and "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        anchors.append(line)
        if line.startswith("## "):
            sections.append(line[3:].strip())
        i += 1
    return anchors, sections


def anchor_matches(line, anchor):
    """An anchor with <placeholders> is a shape; without, an exact match."""
    if "<" in anchor and ">" in anchor:
        parts = re.split(r"(<[^<>]+>)", anchor)
        pattern = "".join(
            ".+" if p.startswith("<") and p.endswith(">") else re.escape(p)
            for p in parts
        )
        return re.fullmatch(pattern, line.rstrip()) is not None
    return line.rstrip() == anchor.rstrip()


def check_readme(root, standards, findings):
    """The README carries the template's anchors in order, slots free."""
    template = standards / "templates" / "README.md"
    anchors, sections = parse_segments(template.read_text(encoding="utf-8"))
    readme = root / "README.md"
    if not readme.exists():
        findings.append("README.md: missing (every repo carries the shape)")
        return
    lines = readme.read_text(encoding="utf-8", errors="replace").splitlines()
    repo_sections = [ln[3:].strip() for ln in lines if ln.startswith("## ")]
    if repo_sections != sections:
        findings.append(
            f"README sections {repo_sections} do not match the "
            f"template's {sections}"
        )
    pos = 0
    for anchor in anchors:
        found = False
        while pos < len(lines):
            if anchor_matches(lines[pos].strip(), anchor.strip()):
                found = True
                pos += 1
                break
            pos += 1
        if not found:
            findings.append(
                f"README: missing anchor (template: {anchor.strip()[:60]})"
            )


def check_whole(root, standards, name, findings):
    """Whole-file verbatim: the copy is the template, byte for byte."""
    template_path = standards / "templates" / name
    repo = root / name
    if not repo.exists():
        findings.append(f"{name}: missing (every repo carries it verbatim)")
        return
    t_lines = [
        ln.rstrip()
        for ln in template_path.read_text(encoding="utf-8").splitlines()
    ]
    r_lines = [
        ln.rstrip()
        for ln in repo.read_text(encoding="utf-8", errors="replace").splitlines()
    ]
    while t_lines and not t_lines[-1]:
        t_lines.pop()
    while r_lines and not r_lines[-1]:
        r_lines.pop()
    if t_lines != r_lines:
        findings.append(
            f"{name}: drifts from the canonical template (copy it verbatim)"
        )


def main():
    """Run the conformance audit; print findings; return the exit code."""
    root = Path(".")
    standards = Path(__file__).resolve().parent.parent
    strict = False
    argv = sys.argv[1:]
    i = 0
    while i < len(argv):
        if argv[i] == "--root" and i + 1 < len(argv):
            root = Path(argv[i + 1])
            i += 2
        elif argv[i] == "--standards" and i + 1 < len(argv):
            standards = Path(argv[i + 1])
            i += 2
        elif argv[i] == "--strict":
            strict = True
            i += 1
        else:
            i += 1
    findings = []
    check_readme(root, standards, findings)
    for name in WHOLE:
        check_whole(root, standards, name, findings)
    if not findings:
        print("template_lint: clean (the canon holds)")
        return 0
    for finding in findings:
        print(f"template_lint: {finding}")
    print(f"template_lint: {len(findings)} findings")
    return 1 if strict else 0


if __name__ == "__main__":
    sys.exit(main())
