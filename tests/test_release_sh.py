"""test_release_sh.py — the tag-at-release helper's contract.

Produces: subprocess cases for release.sh — plan reads the manifest
version, verify enforces the tag–manifest agreement and the annotated
form, cut refuses a dirty tree.
Consumes: tools/release.sh under bash, tests.helpers.git_repo fixtures
(no origin remote — the plan/verify paths are remote-optional).
"""
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import git_repo, run_sh

RELEASE = Path(__file__).resolve().parents[1] / "tools" / "release.sh"

PYPROJECT = '[project]\nname = "fixture"\nversion = "9.9.9"\n'


def tag(repo: Path, name: str) -> None:
    """Cut an annotated tag in the fixture repo."""
    subprocess.run(["git", "tag", "-a", name, "-m", name],
                   cwd=repo, check=True, capture_output=True)


class Plan(unittest.TestCase):
    """The dry view reads the manifest without touching anything."""

    def test_plan_reports_version(self) -> None:
        """plan names the pyproject version and the tag it would cut."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"pyproject.toml": PYPROJECT})
            proc = run_sh(RELEASE, "plan", cwd=repo)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("9.9.9", proc.stdout)
            self.assertIn("v9.9.9", proc.stdout)


class Verify(unittest.TestCase):
    """The post-cut check: annotated, and the manifest must agree."""

    def test_agreeing_tag_passes(self) -> None:
        """An annotated tag at the matching commit verifies clean."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"pyproject.toml": PYPROJECT})
            tag(repo, "v9.9.9")
            proc = run_sh(RELEASE, "verify", "v9.9.9", cwd=repo)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("agrees", proc.stdout)

    def test_disagreeing_tag_fails(self) -> None:
        """A tag whose commit carries another version is refused."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"pyproject.toml": PYPROJECT})
            tag(repo, "v8.8.8")
            proc = run_sh(RELEASE, "verify", "v8.8.8", cwd=repo)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("disagree", proc.stderr)


class CutRefusals(unittest.TestCase):
    """cut's guards fire before any tag is cut."""

    def test_dirty_tree_refuses(self) -> None:
        """An untracked change stops cut with the dirty-tree error."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"pyproject.toml": PYPROJECT})
            (repo / "stray.txt").write_text("uncommitted\n", encoding="utf-8")
            proc = run_sh(RELEASE, "cut", cwd=repo)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("dirty tree", proc.stderr)


if __name__ == "__main__":
    unittest.main()