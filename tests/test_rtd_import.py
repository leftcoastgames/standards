"""test_rtd_import.py — the RTD verb's secret-law guards and badge render.

Produces: subprocess cases — the token-absent and loose-mode refusals,
the list count, and the badge markdown rendered from the slug a stubbed
API returns (no network: curl rides a PATH stub, the token a fixture).
Consumes: tools/rtd_import.sh under bash, RTD_TOKEN_FILE pointed at the
fixtures.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

RTD = Path(__file__).resolve().parents[1] / "tools" / "rtd_import.sh"

STUB_PROJECTS = '{"count": 1, "results": [{"name": "fixture", "slug": "fixture-lcg"}]}'


def run_verb(argv: list, tmp: Path, token: str = "testtoken", mode: int = 0o600) -> subprocess.CompletedProcess:
    """Run the verb with a stubbed curl; token=None points at a missing file."""
    bin_dir = tmp / "bin"
    bin_dir.mkdir(exist_ok=True)
    stub = bin_dir / "curl"
    stub.write_text(f"#!/bin/sh\ncat <<'JSON'\n{STUB_PROJECTS}\nJSON\n", encoding="utf-8")
    stub.chmod(0o755)
    tok = tmp / "token"
    if token is not None:
        tok.write_text(token + "\n", encoding="utf-8")
        tok.chmod(mode)
    env = {**os.environ,
           "PATH": f"{bin_dir}:{os.environ.get('PATH', '')}",
           "RTD_TOKEN_FILE": str(tok)}
    return subprocess.run(["bash", str(RTD), *argv], env=env,
                          capture_output=True, text=True, check=False)


class TokenGuards(unittest.TestCase):
    """The §5 guards fire before anything mutates."""

    def test_missing_token_refuses(self) -> None:
        """No token file — a pointing error and a nonzero exit."""
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_verb(["list"], Path(tmp), token=None)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("no token at", proc.stderr)

    def test_loose_mode_refuses(self) -> None:
        """A token file wider than 600 is refused."""
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_verb(["list"], Path(tmp), mode=0o644)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("chmod 600", proc.stderr)


class Verbs(unittest.TestCase):
    """The network-backed verbs against the stubbed API."""

    def test_list_prints_count(self) -> None:
        """The validation verb reports the project count."""
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_verb(["list"], Path(tmp))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("count: 1", proc.stdout)

    def test_badge_uses_the_api_slug(self) -> None:
        """The badge carries the slug the API assigned, not the repo name."""
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_verb(["badge", "fixture"], Path(tmp))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn(
                "[![Documentation Status](https://readthedocs.org/projects/fixture-lcg/badge/"
                "?version=latest)](https://fixture-lcg.readthedocs.io/en/latest/)",
                proc.stdout)


if __name__ == "__main__":
    unittest.main()