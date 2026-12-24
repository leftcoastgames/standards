"""test_readme_lint.py — the hero-law auditor's rules, on fixtures.
Cases for the class scoping, action links, trailing junk, ops classes.
End-to-end strict runs: a good readme passes, the leak classes fail.
"""
import tempfile
import unittest
from pathlib import Path

import readme_lint
from tests.helpers import git_repo, run_tool

TOOLS = Path(__file__).resolve().parents[1] / "tools"

GOOD_README = """# Fixture

A pitch line for the fixture repo.

Adopt: https://fixture.example

Status: active · build · fixture

## Credits

Self-made.

## License

GPL-3.0-or-later.
"""

BAD_README = """# Fixture

A pitch line for the fixture repo.

## License

Backups sync to nas.dunaway.io nightly.
test"""


class ClassScoping(unittest.TestCase):
    """repo_class reads instructions and falls back to stack shapes."""

    def test_class_line_wins(self) -> None:
        """A declared class: line beats every inference."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "instructions.md").write_text("class: game\n")
            self.assertEqual(readme_lint.repo_class(root), "game")

    def test_pyproject_implies_library(self) -> None:
        """A pyproject without a class line infers the library class."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text('name = "x"\n')
            self.assertEqual(readme_lint.repo_class(root), "library")


class CategoryRead(unittest.TestCase):
    """repo_category reads the two-token form; legacy reads empty."""

    def test_two_token_form_reads_category(self) -> None:
        """class: shipped game reads the shipped category."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "instructions.md").write_text("class: shipped game\n")
            self.assertEqual(readme_lint.repo_category(root), "shipped")

    def test_legacy_class_reads_empty(self) -> None:
        """The legacy single-token class carries no category claim."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "instructions.md").write_text("class: game\n")
            self.assertEqual(readme_lint.repo_category(root), "")


class ActionLinks(unittest.TestCase):
    """The per-class action-link forms inside the ten-line window."""

    def test_shipped_game_play_link(self) -> None:
        """A Play line with a URL satisfies a shipped game."""
        lines = ["# T", "", "Play: https://x.example"]
        self.assertEqual(readme_lint.action_ok(lines, "game", "shipped"), "")

    def test_shipped_game_steam_link(self) -> None:
        """A Steam store line satisfies a shipped game without the word play."""
        lines = ["# T", "", "Wishlist on Steam: https://store.steampowered.com/app/123"]
        self.assertEqual(readme_lint.action_ok(lines, "game", "shipped"), "")

    def test_shipped_game_itch_host(self) -> None:
        """An itch.io URL counts as a launch link on its host alone."""
        lines = ["# T", "", "https://fixture.itch.io/fixture"]
        self.assertEqual(readme_lint.action_ok(lines, "game", "shipped"), "")

    def test_shipped_game_docs_link_finds(self) -> None:
        """A docs link is not a launch link for a shipped game."""
        lines = ["# T", "", "Docs: https://x.example"]
        self.assertIn("no launch link", readme_lint.action_ok(lines, "game", "shipped"))

    def test_unshipped_game_generic_link_passes(self) -> None:
        """An undeployed game owes the generic one link, not a launch link."""
        lines = ["# T", "", "Docs: https://x.example"]
        self.assertEqual(readme_lint.action_ok(lines, "game", "experimental"), "")

    def test_unshipped_game_without_link_finds(self) -> None:
        """A game README with no link at all is still a finding."""
        lines = ["# T", "", "Built with Godot 4.7."]
        self.assertIn("no game-class action link",
                      readme_lint.action_ok(lines, "game", "experimental"))

    def test_library_pip_install(self) -> None:
        """pip install satisfies the library class."""
        lines = ["# T", "", "pip install fixture"]
        self.assertEqual(readme_lint.action_ok(lines, "library"), "")


class TrailingJunk(unittest.TestCase):
    """The stray-fragment tail rule (pykrieg's `test` line class)."""

    def test_stray_word_is_junk(self) -> None:
        """A short bare word after the last section is a finding."""
        self.assertIn("trailing junk", readme_lint.trailing_junk(["## License", "GPL", "test"]))

    def test_prose_sentence_is_not_junk(self) -> None:
        """A sentence ending in punctuation is content, not junk."""
        self.assertEqual(readme_lint.trailing_junk(["## License", "GPL-3.0-or-later."]), "")


class OpsClasses(unittest.TestCase):
    """The #46 classes: internal hosts, restic ids, crontab lines."""

    def test_internal_host_fires(self) -> None:
        """A non-allowlisted fleet subdomain is a finding."""
        hits = readme_lint.ops_leaks(["Backups sync to nas.dunaway.io nightly."])
        self.assertTrue(any("internal dunaway.io host" in h for h in hits))

    def test_allowlisted_host_is_silent(self) -> None:
        """The play domain and the apex never fire."""
        self.assertEqual(readme_lint.ops_leaks(
            ["Play: https://bj21.dunaway.io", "by dunaway.io"]), [])

    def test_long_hex_fires(self) -> None:
        """A 32+ hex token is the restic-id class."""
        hits = readme_lint.ops_leaks(["repo " + "a" * 40])
        self.assertTrue(any("restic" in h for h in hits))

    def test_crontab_fires(self) -> None:
        """A five-field cron line followed by a command is a finding."""
        hits = readme_lint.ops_leaks(["0 3 * * * docker compose up -d"])
        self.assertTrue(any("crontab" in h for h in hits))


class EndToEnd(unittest.TestCase):
    """The real binary against fixture repos, --strict on."""

    def test_good_readme_passes_strict(self) -> None:
        """An infra-class fixture with the full hero block exits 0."""
        with tempfile.TemporaryDirectory() as tmp:
            root = git_repo(Path(tmp) / "repo", {
                "README.md": GOOD_README,
                "docs/instructions.md": "class: infra\n",
            })
            proc = run_tool(TOOLS / "readme_lint.py", "--root", str(root), "--strict", cwd=root)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_shipped_game_steam_readme_passes_strict(self) -> None:
        """A shipped game with a Steam launch link and a hero capture exits 0."""
        with tempfile.TemporaryDirectory() as tmp:
            root = git_repo(Path(tmp) / "repo", {
                "README.md": "# Fixture\n\nA pitch line for the fixture repo.\n\n"
                             "Wishlist on Steam: https://store.steampowered.com/app/123\n\n"
                             "![What it looks like](docs/assets/hero.png)\n\n"
                             "## Credits\n\nSelf-made.\n\n## License\n\nGPL-3.0-or-later.\n",
                "docs/instructions.md": "class: shipped game\n",
                "docs/assets/hero.png": "png",
            })
            proc = run_tool(TOOLS / "readme_lint.py", "--root", str(root), "--strict", cwd=root)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_undeployed_game_docs_link_passes_strict(self) -> None:
        """An experimental game needs the generic link, not a launch link."""
        with tempfile.TemporaryDirectory() as tmp:
            root = git_repo(Path(tmp) / "repo", {
                "README.md": "# Fixture\n\nA pitch line for the fixture repo.\n\n"
                             "Docs: https://fixture.example\n\n"
                             "![What it looks like](docs/assets/hero.png)\n\n"
                             "## Credits\n\nSelf-made.\n\n## License\n\nGPL-3.0-or-later.\n",
                "docs/instructions.md": "class: experimental game\n",
                "docs/assets/hero.png": "png",
            })
            proc = run_tool(TOOLS / "readme_lint.py", "--root", str(root), "--strict", cwd=root)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_bad_readme_fails_strict(self) -> None:
        """Ops leaks and junk tails fail strict with findings."""
        with tempfile.TemporaryDirectory() as tmp:
            root = git_repo(Path(tmp) / "repo", {
                "README.md": BAD_README,
                "docs/instructions.md": "class: infra\n",
            })
            proc = run_tool(TOOLS / "readme_lint.py", "--root", str(root), "--strict", cwd=root)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("internal dunaway.io host", proc.stdout)
            self.assertIn("trailing junk", proc.stdout)


if __name__ == "__main__":
    unittest.main()