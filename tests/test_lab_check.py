"""test_lab_check.py — the dev-loop verb's contract.
An offline lab declines before dispatching; green exits 0; red exits 1.
A queued run at budget end cancels and falls back; usage exits 2.
"""
import subprocess
import tempfile
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1] / "tools" / "lab-check.sh"

STUB_GH = """#!/usr/bin/env bash
if [ -n "${GH_STUB_ARGS:-}" ]; then
  printf '%s\\n' "$*" >> "$GH_STUB_ARGS"
fi
case "$*" in
  *actions/runners*)
    echo "${STUB_ONLINE:-1}"
    ;;
  *"workflow run"*)
    [ "${STUB_DISPATCH_FAILS:-0}" = "0" ] || exit 1
    ;;
  *"run list"*)
    echo "${STUB_RUN_ID:-42}"
    ;;
  *"run view"*--json\\ url*)
    echo "${STUB_URL:-https://example.invalid/runs/42}"
    ;;
  *"run view"*)
    echo "${STUB_STATUS:-completed} ${STUB_CONCLUSION:-success}"
    ;;
  *)
    exit 0
    ;;
esac
"""


def run_check(tmp: Path, *args: str, online: str = "1",
              status: str = "completed", conclusion: str = "success",
              dispatch_fails: bool = False) -> subprocess.CompletedProcess:
    """Run the verb directly (exec bit under test) with gh stubbed."""
    bin_dir = tmp / "bin"
    bin_dir.mkdir(exist_ok=True)
    stub = bin_dir / "gh"
    stub.write_text(STUB_GH, encoding="utf-8")
    stub.chmod(0o755)
    env = {
        "PATH": f"{bin_dir}:/usr/bin:/bin:/usr/local/bin",
        "GH_STUB_ARGS": str(tmp / "gh_args"),
        "STUB_ONLINE": online,
        "STUB_STATUS": status,
        "STUB_CONCLUSION": conclusion,
        "LAB_CHECK_INTERVAL": "1",
    }
    if dispatch_fails:
        env["STUB_DISPATCH_FAILS"] = "1"
    return subprocess.run([str(LAB), *args], env=env,
                          capture_output=True, text=True, check=False)


class Usage(unittest.TestCase):
    """The argument guards."""

    def test_missing_args_print_usage(self) -> None:
        """No repo or branch exits 2 with the usage line."""
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_check(Path(tmp))
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertIn("usage", proc.stderr)

    def test_non_numeric_budget_prints_usage(self) -> None:
        """A garbage budget exits 2 with the usage line."""
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_check(Path(tmp), "standards", "main", "soon")
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertIn("usage", proc.stderr)


class NoRunner(unittest.TestCase):
    """The lab-down path: no dispatch at all."""

    def test_offline_lab_declines_before_dispatching(self) -> None:
        """No online runner exits 1 with the fallback and no dispatch."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            proc = run_check(tmp, "standards", "main", "30", online="0")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("no online runner", proc.stderr)
            self.assertIn("the lab declined", proc.stderr)
            self.assertNotIn("workflow run",
                             (tmp / "gh_args").read_text(encoding="utf-8"))

    def test_a_refused_dispatch_takes_the_fallback(self) -> None:
        """A dispatch rejection exits 1 with the fallback and no run."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            proc = run_check(tmp, "standards", "main", "30", dispatch_fails=True)
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("refused", proc.stderr)
            self.assertIn("the lab declined", proc.stderr)


class Green(unittest.TestCase):
    """The lab answers: green on the conclusion."""

    def test_a_green_run_exits_zero(self) -> None:
        """Completed success exits 0 pointing at the run."""
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_check(Path(tmp), "standards", "main", "30")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("green", proc.stdout)
            self.assertIn("runs/42", proc.stdout)


class Red(unittest.TestCase):
    """The lab answers: red on the conclusion."""

    def test_a_red_run_exits_one_naming_the_local_rerun(self) -> None:
        """Completed failure exits 1 pointing at the fast loop."""
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_check(Path(tmp), "standards", "main", "30",
                             conclusion="failure")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("red", proc.stdout)
            self.assertIn("locally", proc.stdout)


class NoPickup(unittest.TestCase):
    """A run still queued at budget end: cancelled, fallback printed."""

    def test_a_queued_run_cancels_and_takes_the_fallback(self) -> None:
        """Budget spent on queued exits 1, cancels the run, falls back."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            proc = run_check(tmp, "standards", "main", "2",
                             status="queued", conclusion="pending")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("no pickup", proc.stderr)
            self.assertIn("the lab declined", proc.stderr)
            self.assertIn("run cancel",
                          (tmp / "gh_args").read_text(encoding="utf-8"))


class InProgress(unittest.TestCase):
    """A picked-up run outlives the budget: named, never cancelled."""

    def test_budget_spent_in_progress_leaves_the_run_alive(self) -> None:
        """An in-progress run at budget end exits 1 without cancelling."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            proc = run_check(tmp, "standards", "main", "2",
                             status="in_progress", conclusion="pending")
            self.assertEqual(proc.returncode, 1, proc.stderr)
            self.assertIn("in progress", proc.stderr)
            self.assertNotIn("run cancel",
                             (tmp / "gh_args").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
