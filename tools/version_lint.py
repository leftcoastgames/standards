#!/usr/bin/env python3
"""version_lint.py — the version law (semver increments, no stale refs).
The version is a semver increment that never regresses below the highest v-tag.
Every vX.Y.Z mention in the root markdown equals the current version; docs/ exempt."""
import re
import subprocess
import sys
from pathlib import Path

SEMVER = re.compile(r"^\d+\.\d+\.\d+([-+][\w.]+)?$")
TAG = re.compile(r"^v(\d+\.\d+\.\d+)$")


def semver_key(version):
    """The sortable key of a bare semver string."""
    return tuple(int(part) for part in version.split("-")[0].split("."))


def latest_tag(root):
    """The highest vX.Y.Z tag by version sort, or an empty string."""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "tag", "--sort=-v:refname"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()
    except (subprocess.CalledProcessError, OSError):
        return ""
    for tag in out:
        match = TAG.match(tag.strip())
        if match:
            return match.group(1)
    return ""


def manifest_version(root):
    """The manifest's version field, or an empty string."""
    for manifest, pattern in (
        (root / "package.json", r'"version"\s*:\s*"([^"]+)"'),
        (root / "pyproject.toml", r'^version\s*=\s*"([^"]+)"'),
    ):
        if manifest.exists():
            found = re.search(
                pattern, manifest.read_text(encoding="utf-8"), re.MULTILINE
            )
            if found:
                return found.group(1)
    return ""


def auto_version(root):
    """The manifest version, else the highest v-tag, else empty."""
    found = manifest_version(root)
    return found if found else latest_tag(root)


def check_version(current, max_tag, findings):
    """Validity plus the increment law: never below the highest tag."""
    if not SEMVER.match(current):
        findings.append(f"version '{current}' is not MAJOR.MINOR.PATCH")
        return
    if max_tag:
        if semver_key(current) < semver_key(max_tag):
            findings.append(
                f"version {current} is a regression below the highest tag v{max_tag}"
            )


def check_scrub(root, current, findings):
    """Every vX.Y.Z in the root markdown must equal the current version."""
    for md in sorted(root.glob("*.md")):
        if md.name == "AGENTS.md":
            continue  # the law's own file: symlinked fleet-wide, exempt
        text = md.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(r"\bv(\d+\.\d+\.\d+)\b", text):
            if match.group(1) != current:
                findings.append(
                    f"{md.name}: stale version reference v{match.group(1)} "
                    f"(current {current})"
                )


def main():
    """Run the version law; print findings; return the exit code."""
    root = Path(".")
    version = ""
    strict = False
    argv = sys.argv[1:]
    i = 0
    while i < len(argv):
        if argv[i] == "--version" and i + 1 < len(argv):
            version = argv[i + 1]
            i += 2
        elif argv[i] == "--root" and i + 1 < len(argv):
            root = Path(argv[i + 1])
            i += 2
        elif argv[i] == "--strict":
            strict = True
            i += 1
        else:
            i += 1
    findings = []
    if not version:
        version = auto_version(root)
    if not version:
        findings.append(
            "no version found: pass --version, or declare one in the manifest"
        )
    else:
        max_tag = latest_tag(root)
        check_version(version, max_tag, findings)
        check_scrub(root, version, findings)
    if not findings:
        print(f"version_lint: clean (the version law holds for {version})")
        return 0
    for finding in findings:
        print(f"version_lint: {finding}")
    print(f"version_lint: {len(findings)} findings")
    return 1 if strict else 0


if __name__ == "__main__":
    sys.exit(main())
