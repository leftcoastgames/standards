"""test_vendor_sh.py — the re-vendor verb's copy, add, and drift behavior.
A fixture law repo with canonical tools meets a repo carrying a stale copy.
--check reports drift, the refresh updates, and named tools add explicitly.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

VENDOR = Path(__file__).resolve().parents[1] / "tools" / "vendor.sh"
CANONICAL = {"x.py": "canonical x\n", "y.sh": "canonical y\n"}


def make_world(tmp: Path):
    """A law repo with canonical tools + a repo carrying a stale x.py."""
    law = tmp / "law"
    (law / "tools").mkdir(parents=True)
    for name, text in CANONICAL.items():
        (law / "tools" / name).write_text(text, encoding="utf-8")
    repo = tmp / "repo"
    (repo / "tools").mkdir(parents=True)
    (repo / "tools" / "x.py").write_text("stale x\n", encoding="utf-8")
    # the verb's fleet sweep only walks clones (the .git check, like sweep.py)
    subprocess.run(["git", "init", "-q"], cwd=law, check=True)
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    return law, repo


def run_verb(argv: list, tmp: Path) -> subprocess.CompletedProcess:
    """Run the verb with the env pointed at the fixture world."""
    env = {**os.environ,
           "VENDOR_STANDARDS": str(tmp / "law"),
           "VENDOR_PROJECTS": str(tmp)}
    return subprocess.run(["bash", str(VENDOR), *argv], env=env,
                          capture_output=True, text=True, check=False)


class Check(unittest.TestCase):
    """--check reports drift and exits 1 without touching anything."""

    def test_check_reports_drift(self) -> None:
        """A stale copy is drift, and the exit code carries it."""
        with tempfile.TemporaryDirectory() as tmp:
            make_world(Path(tmp))
            proc = run_verb(["--check", "repo"], Path(tmp))
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("drift", proc.stdout)

    def test_check_clean_when_current(self) -> None:
        """A fresh copy is current — exit 0, no drift line."""
        with tempfile.TemporaryDirectory() as tmp:
            law, repo = make_world(Path(tmp))
            (repo / "tools" / "x.py").write_text(CANONICAL["x.py"], encoding="utf-8")
            proc = run_verb(["--check", "repo"], Path(tmp))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertNotIn("drift", proc.stdout)


class Refresh(unittest.TestCase):
    """The implicit refresh updates carried copies and never adds."""

    def test_refresh_updates_stale_copy(self) -> None:
        """The stale x.py becomes canonical; y.sh is not added implicitly."""
        with tempfile.TemporaryDirectory() as tmp:
            law, repo = make_world(Path(tmp))
            proc = run_verb(["repo"], Path(tmp))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("copied", proc.stdout)
            self.assertEqual((repo / "tools" / "x.py").read_text(encoding="utf-8"),
                             CANONICAL["x.py"])
            self.assertFalse((repo / "tools" / "y.sh").exists())

    def test_named_tool_adds_explicitly(self) -> None:
        """A named tool is added even when the repo never carried it."""
        with tempfile.TemporaryDirectory() as tmp:
            law, repo = make_world(Path(tmp))
            proc = run_verb(["repo", "y.sh"], Path(tmp))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual((repo / "tools" / "y.sh").read_text(encoding="utf-8"),
                             CANONICAL["y.sh"])

    def test_unknown_tool_refuses(self) -> None:
        """A tool that is not canonical is refused loudly."""
        with tempfile.TemporaryDirectory() as tmp:
            make_world(Path(tmp))
            proc = run_verb(["repo", "nope.py"], Path(tmp))
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("not a canonical standards tool", proc.stderr)

    def test_all_refreshes_every_repo(self) -> None:
        """--all sweeps the fleet root and updates carried copies."""
        with tempfile.TemporaryDirectory() as tmp:
            law, repo = make_world(Path(tmp))
            proc = run_verb(["--all"], Path(tmp))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual((repo / "tools" / "x.py").read_text(encoding="utf-8"),
                             CANONICAL["x.py"])


if __name__ == "__main__":
    unittest.main()
