"""test_sweep.py — the fleet sweep verb's wave rules and filing behavior.
Unit cases for the two-token class rule over fixture instruction files.
End-to-end runs over a stubbed gh prove dedupe, filing, and dry-run safety.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import sweep
from tests.helpers import git_repo

SWEEP = Path(__file__).resolve().parents[1] / "tools" / "sweep.py"
GOOD_README = """# Fixture

A pitch line for the fixture repo.

Adopt: https://fixture.example

Status: experimental · build · fixture

## Credits

Self-made.

## License

GPL-3.0-or-later.
"""

def write_instructions(root: Path, cls: str = "", mode: bool = False) -> None:
    """Write docs/instructions.md with the given class line and mode marker."""
    lines = []
    if mode:
        lines.append("**mode: build**")
    if cls:
        lines.append(cls)
    docs = root / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "instructions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


class ClassRule(unittest.TestCase):
    """The wave-A rule: two-token class line, no surviving mode line."""

    def test_two_token_passes(self) -> None:
        """A category plus a known kind is conforming."""
        with tempfile.TemporaryDirectory() as tmp:
            write_instructions(Path(tmp), "class: shipped game")
            self.assertEqual(sweep.class_findings(Path(tmp)), [])

    def test_category_only_passes(self) -> None:
        """A bare category (kind optional) is conforming."""
        with tempfile.TemporaryDirectory() as tmp:
            write_instructions(Path(tmp), "class: infrastructure")
            self.assertEqual(sweep.class_findings(Path(tmp)), [])

    def test_legacy_token_fails(self) -> None:
        """The legacy single-token game form is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            write_instructions(Path(tmp), "class: game")
            findings = sweep.class_findings(Path(tmp))
            self.assertEqual(len(findings), 1)
            self.assertIn("legacy", findings[0])

    def test_missing_line_fails(self) -> None:
        """A missing class line is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            write_instructions(Path(tmp))
            findings = sweep.class_findings(Path(tmp))
            self.assertEqual(len(findings), 1)
            self.assertIn("missing", findings[0])

    def test_mode_line_fails(self) -> None:
        """A surviving bold mode line is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            write_instructions(Path(tmp), "class: experimental", mode=True)
            findings = sweep.class_findings(Path(tmp))
            self.assertEqual(len(findings), 1)
            self.assertIn("mode: line survives", findings[0])

    def test_unknown_kind_fails(self) -> None:
        """A kind outside the closed set is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            write_instructions(Path(tmp), "class: shipped widget")
            findings = sweep.class_findings(Path(tmp))
            self.assertEqual(len(findings), 1)
            self.assertIn("kind", findings[0])

class LaneRule(unittest.TestCase):
    """The lane rule: self-hosted only under the unified dispatch expression."""

    def test_unified_expression_passes(self) -> None:
        """The canonical expression on runs-on and runner is conforming."""
        text = ("jobs:\n  check:\n    runs-on: ${{ github.event_name == 'workflow_dispatch'"
                " && 'self-hosted' || 'ubuntu-latest' }}\n      runner: ${{ github.event_name"
                " == 'workflow_dispatch' && 'self-hosted' || 'ubuntu-latest' }}\n")
        self.assertEqual(sweep.lane_findings_text(text), [])

    def test_hosted_literal_passes(self) -> None:
        """A hosted literal never drifts."""
        text = "jobs:\n  check:\n    runs-on: ubuntu-latest\n"
        self.assertEqual(sweep.lane_findings_text(text), [])

    def test_bare_self_hosted_fails(self) -> None:
        """A bare self-hosted array is a finding naming the value."""
        findings = sweep.lane_findings_text(
            "jobs:\n  check:\n    runs-on: [self-hosted, linux, x64]\n")
        self.assertEqual(len(findings), 1)
        self.assertIn("self-hosted", findings[0])

    def test_legacy_pull_request_mapping_fails(self) -> None:
        """The pre-flip pull_request-to-ubuntu-latest mapping is a finding."""
        findings = sweep.lane_findings_text(
            "jobs:\n  check:\n    runs-on: ${{ github.event_name == 'pull_request'"
            " && 'ubuntu-latest' || 'self-hosted' }}\n")
        self.assertEqual(len(findings), 1)

    def test_push_conditional_self_hosted_fails(self) -> None:
        """A push-to-self-hosted mapping is a finding."""
        findings = sweep.lane_findings_text(
            "jobs:\n  check:\n    runs-on: ${{ github.event_name == 'push'"
            " && 'self-hosted' || 'ubuntu-latest' }}\n")
        self.assertEqual(len(findings), 1)


STUB_GH = """#!/usr/bin/env bash
[ -n "$GH_SWEEP_LOG" ] && printf '%s\\n' "$*" >> "$GH_SWEEP_LOG"
case "$*" in
  *repo*view*) printf '%s' "${GH_SWEEP_TOPIC:-experimental}" ;;
  *issue*create*) printf '%s' "${GH_SWEEP_CREATE_URL:-https://github.com/leftcoastgames/fail/issues/99}" ;;
  *issue*list*)
    case "$*" in
      *closed*) printf '%s' "${GH_SWEEP_CLOSED_JSON:-[]}" ;;
      *) printf '%s' "${GH_SWEEP_LIST_JSON:-[]}" ;;
    esac ;;
  *) printf '%s' '{}' ;;
esac
"""

CLASS_OPEN = json.dumps([{"number": 27, "title": "Set class: experimental and drop the mode line — the category taxonomy landed"}])
README_OPEN = json.dumps([{"number": 7, "title": "Bring the README to the hero law + stand up the docs site"}])
COMMENTS_OPEN = json.dumps([{"number": 10, "title": "Bring every script under the extended comment-law audit"}])
LANE_OPEN = json.dumps([{"number": 11, "title": "Adopt the unified lane expression in ci.yml — verdicts hosted, the lab serves dispatch"}])


CONFORM_CI = '''name: CI

on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  check:
    runs-on: ${{ github.event_name == 'workflow_dispatch' && 'self-hosted' || 'ubuntu-latest' }}
    steps:
      - run: echo hi
'''
DRIFT_CI = '''name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  check:
    runs-on: [self-hosted, linux, x64]
    steps:
      - run: echo hi
'''


def fixture_projects(tmp: Path) -> Path:
    """A projects tree: one conforming repo and one failing all four waves."""
    projects = tmp / "projects"
    clean = git_repo(projects / "clean", {
        "README.md": GOOD_README,
        "docs/instructions.md": "class: experimental docs-only\n",
        ".github/workflows/ci.yml": CONFORM_CI,
    }, remote="git@github.com:leftcoastgames/clean.git")
    failing = git_repo(projects / "fail", {
        "README.md": "# broken\n\nno action link here\n",
        "docs/instructions.md": "**mode: build**\nclass: game\n",
        "tools/broken.py": "x = 1\n",
        ".github/workflows/ci.yml": DRIFT_CI,
    }, remote="git@github.com:leftcoastgames/fail.git")
    return projects


def run_sweep(projects: Path, tmp: Path, *args: str, env_extra: dict = None) -> tuple:
    """Run the sweep against the fixture tree with gh stubbed; (proc, log path)."""
    bin_dir = tmp / "bin"
    bin_dir.mkdir(exist_ok=True)
    stub = bin_dir / "gh"
    stub.write_text(STUB_GH, encoding="utf-8")
    stub.chmod(0o755)
    log = tmp / "gh-calls.log"
    env = {**os.environ,
           "PATH": f"{bin_dir}:{os.environ.get('PATH', '')}",
           "GH_SWEEP_LOG": str(log),
           **(env_extra or {})}
    proc = subprocess.run([sys.executable, str(SWEEP), "--projects", str(projects), *args],
                          env=env, capture_output=True, text=True, check=False)
    return proc, log


def create_calls(log: Path) -> list:
    """The recorded gh invocations that created an issue."""
    return [l for l in log.read_text().splitlines() if "issue create" in l]


class Filing(unittest.TestCase):
    """The dedupe/file/re-file/dry-run behavior over the stubbed gh."""

    def test_dry_run_creates_nothing(self) -> None:
        """--dry-run reports would-file and never calls issue create."""
        with tempfile.TemporaryDirectory() as tmp:
            projects = fixture_projects(Path(tmp))
            proc, log = run_sweep(projects, Path(tmp), "--dry-run")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(create_calls(log), [])
            self.assertIn("would file", proc.stdout)
            self.assertIn("readme: clean", proc.stdout)

    def test_failing_repo_files_one_per_wave(self) -> None:
        """A repo failing all three waves gains one issue per wave."""
        with tempfile.TemporaryDirectory() as tmp:
            projects = fixture_projects(Path(tmp))
            proc, log = run_sweep(projects, Path(tmp))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            creates = create_calls(log)
            self.assertEqual(len(creates), 4)
            self.assertTrue(all("-R leftcoastgames/fail" in c for c in creates))
            self.assertIn("readme: clean", proc.stdout)

    def test_open_issues_dedupe(self) -> None:
        """An open wave issue dedupes — nothing files, the number is cited."""
        with tempfile.TemporaryDirectory() as tmp:
            projects = fixture_projects(Path(tmp))
            proc, log = run_sweep(projects, Path(tmp), "--dry-run", env_extra={
                "GH_SWEEP_LIST_JSON": CLASS_OPEN,
                "GH_SWEEP_CLOSED_JSON": json.dumps([
                    {"number": 7, "title": "Bring the README to the hero law + stand up the docs site"},
                    {"number": 10, "title": "Bring every script under the extended comment-law audit"},
                ]),
                "GH_SWEEP_CREATE_URL": "https://github.com/leftcoastgames/fail/issues/31",
            })
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertNotIn("issue create", log.read_text())
            self.assertIn("open #27", proc.stdout)
            self.assertIn("re-filed (dry)", proc.stdout)

    def test_open_issues_dedupe_all_waves(self) -> None:
        """All four waves open dedupes to four cited numbers, zero creates."""
        with tempfile.TemporaryDirectory() as tmp:
            projects = fixture_projects(Path(tmp))
            proc, log = run_sweep(projects, Path(tmp), env_extra={
                "GH_SWEEP_LIST_JSON": json.dumps([
                    {"number": 27, "title": "Set class: experimental and drop the mode line — the category taxonomy landed"},
                    {"number": 7, "title": "Bring the README to the hero law + stand up the docs site"},
                    {"number": 10, "title": "Bring every script under the extended comment-law audit"},
                    {"number": 11, "title": "Adopt the unified lane expression in ci.yml — verdicts hosted, the lab serves dispatch"},
                ]),
            })
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(create_calls(log), [])
            self.assertIn("open #27", proc.stdout)
            self.assertIn("open #7", proc.stdout)
            self.assertIn("open #10", proc.stdout)
            self.assertIn("open #11", proc.stdout)

    def test_closed_issue_refiles(self) -> None:
        """A closed wave issue with the repo still failing re-files, citing it."""
        with tempfile.TemporaryDirectory() as tmp:
            projects = fixture_projects(Path(tmp))
            proc, log = run_sweep(projects, Path(tmp), env_extra={
                "GH_SWEEP_LIST_JSON": json.dumps([
                    {"number": 27, "title": "Set class: experimental and drop the mode line — the category taxonomy landed"},
                    {"number": 10, "title": "Bring every script under the extended comment-law audit"},
                    {"number": 11, "title": "Adopt the unified lane expression in ci.yml — verdicts hosted, the lab serves dispatch"},
                ]),
                "GH_SWEEP_CLOSED_JSON": README_OPEN,
                "GH_SWEEP_CREATE_URL": "https://github.com/leftcoastgames/fail/issues/31",
            })
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            creates = create_calls(log)
            self.assertEqual(len(creates), 1)
            self.assertIn("-R leftcoastgames/fail", creates[0])
            self.assertIn("filed #31", proc.stdout)
            self.assertIn("Bring the README to the hero law", creates[0])
            self.assertIn("Re-filed: #7", creates[0])


if __name__ == "__main__":
    unittest.main()