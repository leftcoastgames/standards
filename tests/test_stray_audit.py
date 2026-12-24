"""test_stray_audit.py — the committed-accident audit's contract.

Produces: subprocess cases for stray_audit.py — the chess-the-rts
`bool` (a 0-byte junk-named root file) is a finding naming the path,
the declared empties and conventional root files pass, junk names
with content still fail, and the pykrieg README tail ('test' alone)
is a finding; a clean tree exits 0.
Consumes: tools/stray_audit.py via tests.helpers.run_tool over
git_repo fixtures.
"""
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import git_repo, run_tool

AUDIT = Path(__file__).resolve().parents[1] / "tools" / "stray_audit.py"


def audit(repo: Path) -> subprocess.CompletedProcess:
    """Run the audit against the fixture repo."""
    return run_tool(AUDIT, "--root", str(repo), cwd=repo)


class ZeroByte(unittest.TestCase):
    """The 0-byte rule — chess-the-rts's `bool` is the founding case."""

    def test_zero_byte_junk_root_file_fails(self) -> None:
        """A 0-byte `bool` at the root is a finding naming the path."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"bool": "", "README.md": "# x\n"})
            proc = audit(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("bool", proc.stdout)
            self.assertIn("0-byte", proc.stdout)

    def test_declared_empties_pass(self) -> None:
        """.gitkeep, py.typed, and .gdignore are exempt by design."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {".gitkeep": "", "pkg/py.typed": "",
                             "game/addons/x/.gdignore": "", "README.md": "# x\n"})
            proc = audit(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)
            self.assertIn("clean", proc.stdout)


class JunkNames(unittest.TestCase):
    """The junk-name rule — misfired redirects at the root."""

    def test_junk_name_with_content_fails(self) -> None:
        """A root `test` carrying content is still a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {"test": "noise\n", "README.md": "# x\n"})
            proc = audit(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("test", proc.stdout)
            self.assertIn("junk-named", proc.stdout)

    def test_conventional_root_files_pass(self) -> None:
        """LICENSE and Dockerfile at the root are convention, not junk."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {"LICENSE": "text\n", "Dockerfile": "FROM x\n"})
            proc = audit(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)


class MarkdownTail(unittest.TestCase):
    """The README-tail rule — pykrieg's stray `test` line."""

    def test_trailing_placeholder_fails(self) -> None:
        """A lone 'test' as the last line of a README is a finding."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {"README.md": "# title\n\nreal content\n\ntest\n"})
            proc = audit(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("README.md", proc.stdout)
            self.assertIn("placeholder", proc.stdout)

    def test_normal_tail_passes(self) -> None:
        """A README ending in real content exits clean."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {"README.md": "# title\n\nreal content\n"})
            proc = audit(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)


class ExecBit(unittest.TestCase):
    """The mode law (#88): the exec bit follows the shebang."""

    def test_shebang_without_exec_bit_fails(self) -> None:
        """A shebang script committed 644 is a finding — wait-for.sh's bug."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {"tools/run.sh": "#!/bin/sh\necho hi\n",
                             "README.md": "# x\n"})
            proc = audit(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("tools/run.sh", proc.stdout)
            self.assertIn("exec bit", proc.stdout)

    def test_shebang_with_exec_bit_passes(self) -> None:
        """A shebang script committed 755 is the law's shape."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {"tools/run.sh": "#!/bin/sh\necho hi\n",
                             "README.md": "# x\n"}, execs=("tools/run.sh",))
            proc = audit(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_sourced_library_without_shebang_passes(self) -> None:
        """A sourced library carries neither shebang nor exec bit."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {"deploy/lib.sh": "# lib.sh — the sourced ritual.\n",
                             "README.md": "# x\n"})
            proc = audit(repo)
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_exec_bit_without_shebang_fails(self) -> None:
        """An executable .sh without a shebang is a finding — nothing can run it."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {"deploy/lib.sh": "# lib.sh — the sourced ritual.\n",
                             "README.md": "# x\n"}, execs=("deploy/lib.sh",))
            proc = audit(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("without a shebang", proc.stdout)

    def test_extensionless_hook_needs_the_bit(self) -> None:
        """A shebang hook committed 644 is a finding — git skips it silently."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo",
                            {"hooks/pre-commit": "#!/bin/sh\n# the leak gate.\n",
                             "README.md": "# x\n"})
            proc = audit(repo)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("hooks/pre-commit", proc.stdout)


if __name__ == "__main__":
    unittest.main()
