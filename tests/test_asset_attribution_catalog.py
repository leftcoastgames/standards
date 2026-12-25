"""test_asset_attribution_catalog.py — the catalog mode's claims and gaps.
A fixture with a catalog.json and tracked assets: claimed passes, unclaimed fails with exit 1.
A missing catalog exits 2; fileless entries stay legal.
"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import git_repo

TOOL = Path(__file__).resolve().parents[1] / "tools" / "asset_attribution_check.py"


def run_tool(repo: Path, catalog: Path) -> subprocess.CompletedProcess:
    """Run the credits gate in catalog mode against the fixture repo."""
    return subprocess.run(
        ["python3", str(TOOL), "--catalog", str(catalog),
         "--assets", "godot/assets"],
        cwd=repo, capture_output=True, text=True, check=False)


def fixture(tmp: Path, catalog: dict, assets: dict):
    """A repo whose godot/assets carries the catalog plus tracked assets."""
    files = {"godot/assets/catalog.json": json.dumps(catalog)}
    for name in assets:
        files[f"godot/assets/{name}"] = "asset\n"
    return git_repo(Path(tmp) / "repo", files)


class Catalog(unittest.TestCase):
    """The catalog mode: credited trees pass, gaps fail loudly."""

    def test_claimed_tree_passes(self):
        """Every tracked asset carries a catalog claim — exit 0."""
        with tempfile.TemporaryDirectory() as tmp:
            catalog = [{"id": "tex", "name": "Dirt", "author": "ambientCG",
                        "license": "CC0", "path": "tex_dirt.png"}]
            repo = fixture(tmp, catalog, ["tex_dirt.png"])
            proc = run_tool(repo, repo / "godot/assets/catalog.json")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("all credited", proc.stdout)

    def test_unclaimed_asset_fails(self):
        """A tracked asset without a claim fails with exit 1."""
        with tempfile.TemporaryDirectory() as tmp:
            catalog = [{"id": "tex", "name": "Dirt", "author": "ambientCG",
                        "license": "CC0", "path": "tex_dirt.png"}]
            repo = fixture(tmp, catalog, ["tex_dirt.png", "tex_sand.png"])
            proc = run_tool(repo, repo / "godot/assets/catalog.json")
            self.assertEqual(proc.returncode, 1)
            self.assertIn("tex_sand.png", proc.stderr)

    def test_paths_list_claims_every_file(self):
        """A paths list claims each file it names."""
        with tempfile.TemporaryDirectory() as tmp:
            catalog = [{"id": "mesh", "name": "Shovel", "author": "Quaternius",
                        "license": "CC0",
                        "paths": ["meshes/shovel.gltf", "meshes/shovel.bin"]}]
            repo = fixture(tmp, catalog,
                           ["meshes/shovel.gltf", "meshes/shovel.bin"])
            proc = run_tool(repo, repo / "godot/assets/catalog.json")
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_fileless_entry_is_legal(self):
        """A fileless entry (a procedural asset) breaks nothing."""
        with tempfile.TemporaryDirectory() as tmp:
            catalog = [{"id": "sky", "name": "Procedural Sky", "author": "owner",
                        "license": "CC0"}]
            repo = fixture(tmp, catalog, [])
            proc = run_tool(repo, repo / "godot/assets/catalog.json")
            self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_missing_catalog_exits_2(self):
        """No catalog on disk is a usage/IO failure, not uncredited assets."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = fixture(tmp, [], [])
            (repo / "godot/assets/catalog.json").unlink()
            proc = run_tool(repo, repo / "godot/assets/catalog.json")
            self.assertEqual(proc.returncode, 2)
            self.assertIn("catalog missing", proc.stderr)


if __name__ == "__main__":
    unittest.main()