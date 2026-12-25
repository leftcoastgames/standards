"""test_link_sh.py — the single-source verb's link, check, and scope behavior.
A fixture law repo with canonical tools meets a repo carrying a stale copy and a repo-specific tool.
--check reports the copy; conversion links canonical-backed copies and spares repo-specific tools.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

LINK = Path(__file__).resolve().parents[1] / "tools" / "link.sh"
CANONICAL = {"x.py": "canonical x\n", "y.sh": "canonical y\n"}


def make_world(tmp: Path):
    """A law repo with canonical tools + a repo carrying a copy and a repo-specific tool."""
    law = tmp / "law"
    (law / "tools").mkdir(parents=True)
    for name, text in CANONICAL.items():
        (law / "tools" / name).write_text(text, encoding="utf-8")
    repo = tmp / "repo"
    (repo / "tools").mkdir(parents=True)
    (repo / "tools" / "x.py").write_text("stale x\n", encoding="utf-8")
    (repo / "tools" / "recon.py").write_text("repo-specific\n", encoding="utf-8")
    # the verb's fleet sweep only walks clones (the .git check, like sweep.py)
    subprocess.run(["git", "init", "-q"], cwd=law, check=True)
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    return law, repo


def run_verb(argv: list, tmp: Path) -> subprocess.CompletedProcess:
    """Run the verb with the env pointed at the fixture world."""
    env = {**os.environ,
           "LINK_STANDARDS": str(tmp / "law"),
           "LINK_PROJECTS": str(tmp)}
    return subprocess.run(["bash", str(LINK), *argv], env=env,
                          capture_output=True, text=True, check=False)


class Check(unittest.TestCase):
    """--check reports the copy and exits 1 without touching anything."""

    def test_check_reports_copy_and_exits_1(self):
        """--check reports the copy and exits 1 without touching anything."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            law, repo = make_world(tmp)
            result = run_verb(["--check", "repo"], tmp)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("copy (should be a link)", result.stdout)
            self.assertTrue((repo / "tools" / "x.py").is_file())
            self.assertFalse((repo / "tools" / "x.py").is_symlink())


class Convert(unittest.TestCase):
    """Conversion links canonical-backed copies and leaves the rest alone."""

    def test_convert_links_copy_and_spares_repo_specific(self):
        """Conversion links the canonical-backed copy and spares the repo-specific tool."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            law, repo = make_world(tmp)
            result = run_verb(["repo"], tmp)
            self.assertEqual(result.returncode, 0)
            x = repo / "tools" / "x.py"
            self.assertTrue(x.is_symlink())
            self.assertEqual(
                os.path.realpath(x), str(law / "tools" / "x.py"))
            self.assertEqual(
                os.readlink(x), "../../law/tools/x.py")
            self.assertTrue((repo / "tools" / "recon.py").is_file())
            self.assertFalse((repo / "tools" / "recon.py").is_symlink())
            self.assertEqual(x.read_text(encoding="utf-8"), "canonical x\n")

    def test_named_convert_leaves_others(self):
        """Named conversion links only the named tool."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            law, repo = make_world(tmp)
            (repo / "tools" / "y.sh").write_text("stale y\n", encoding="utf-8")
            result = run_verb(["repo", "y.sh"], tmp)
            self.assertEqual(result.returncode, 0)
            self.assertTrue((repo / "tools" / "y.sh").is_symlink())
            self.assertTrue((repo / "tools" / "x.py").is_file())

    def test_check_clean_after_conversion(self):
        """After conversion, --check passes clean."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            law, repo = make_world(tmp)
            run_verb(["repo"], tmp)
            result = run_verb(["--check", "repo"], tmp)
            self.assertEqual(result.returncode, 0)

    def test_dangling_link_is_drift(self):
        """A link whose target went missing reports as drift."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            law, repo = make_world(tmp)
            run_verb(["repo"], tmp)
            (law / "tools" / "x.py").unlink()
            result = run_verb(["--check", "repo"], tmp)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("dangling link", result.stdout)


if __name__ == "__main__":
    unittest.main()