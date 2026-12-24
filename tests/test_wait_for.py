"""test_wait_for.py — the background-wait one-liner's contract.

Produces: subprocess cases for wait-for.sh — the sentinel present at
rest exits immediately, the sentinel landing mid-wait exits the
moment it appears, the spent budget fails pointing at the file, and
missing arguments print the usage.
Consumes: tools/wait-for.sh invoked directly (the documented form —
the exec bit is part of the contract, #88), WAIT_FOR_INTERVAL=1 so
the cases run in seconds instead of the 5s field default.
"""
import os
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

WAIT = Path(__file__).resolve().parents[1] / "tools" / "wait-for.sh"


def run_wait(*args: str) -> subprocess.CompletedProcess:
    """Run the one-liner directly (exec bit under test) with the fast interval."""
    env = {**os.environ, "WAIT_FOR_INTERVAL": "1"}
    return subprocess.run([str(WAIT), *args], env=env,
                          capture_output=True, text=True, check=False)


class AtRest(unittest.TestCase):
    """The sentinel already present — law 1's early exit."""

    def test_sentinel_present_exits_now(self) -> None:
        """A log already carrying the sentinel exits 0 at once."""
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "e2e.log"
            log.write_text("noise\nEXIT: 0 (green)\n", encoding="utf-8")
            proc = run_wait(str(log), "EXIT:", "10")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("seen after 0s", proc.stdout)


class MidWait(unittest.TestCase):
    """The sentinel lands while the loop is running."""

    def test_sentinel_lands_mid_wait(self) -> None:
        """A late sentinel exits 0 well before the budget is spent."""
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "e2e.log"
            log.write_text("noise\n", encoding="utf-8")

            def land() -> None:
                """The background job writes its EXIT line."""
                log.write_text("noise\nEXIT: 0\n", encoding="utf-8")

            timer = threading.Timer(1.0, land)
            timer.start()
            proc = run_wait(str(log), "EXIT:", "30")
            timer.join()
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("seen after", proc.stdout)


class SpentBudget(unittest.TestCase):
    """No sentinel inside the budget — the pointing failure."""

    def test_spent_budget_fails_pointing(self) -> None:
        """A budget spent without the sentinel exits 1 naming both."""
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "e2e.log"
            log.write_text("noise\n", encoding="utf-8")
            proc = run_wait(str(log), "EXIT:", "2")
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("budget spent", proc.stderr)
            self.assertIn("EXIT:", proc.stderr)


class Usage(unittest.TestCase):
    """The argument guards."""

    def test_missing_args_print_usage(self) -> None:
        """No file/sentinel exits 2 with the usage line."""
        proc = run_wait()
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("usage", proc.stderr)


if __name__ == "__main__":
    unittest.main()
