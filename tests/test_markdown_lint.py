"""test_markdown_lint.py — the docs gate's directive-line skipping.

Produces: subprocess cases proving commented-out links and images carry
no lint weight while the live forms still fail the broken-link check.
Consumes: tools/markdown_lint.py via subprocess and
tests.helpers.git_repo for the throwaway repos.
"""
import tempfile
import unittest
from pathlib import Path

from tests.helpers import git_repo, run_tool

TOOLS = Path(__file__).resolve().parents[1] / "tools"


class CommentSkipping(unittest.TestCase):
    """Directive lines are weight; live broken links still fail."""

    def test_commented_dead_link_is_clean(self) -> None:
        """A commented-out image with an unresolvable target passes."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {
                "README.md": "# T\n\n<!-- ![x](docs/assets/ghost.png) -->\n\ntext\n",
            })
            proc = run_tool(TOOLS / "markdown_lint.py", cwd=repo)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_live_dead_link_fails(self) -> None:
        """The same image, live, is the broken-link violation."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = git_repo(Path(tmp) / "repo", {
                "README.md": "# T\n\n![x](docs/assets/ghost.png)\n\ntext\n",
            })
            proc = run_tool(TOOLS / "markdown_lint.py", cwd=repo)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("broken link", proc.stderr)


if __name__ == "__main__":
    unittest.main()