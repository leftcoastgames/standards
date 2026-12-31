"""test_nudge.py — the long-lane watcher's contract.
Registration returns at once; the watcher pings once on the landing.
No config declines; a landed sentinel spawns nothing; the watch is unbounded.
"""
import http.server
import os
import subprocess
import tempfile
import threading
import time
import unittest
from collections.abc import Callable
from pathlib import Path

NUDGE = Path(__file__).resolve().parents[1] / "tools" / "nudge.sh"
REPO = "reponame"


def wait_until(predicate: Callable[[], bool], timeout: float = 20.0) -> bool:
    """Poll a predicate to a deadline; true the moment it ever holds."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.2)
    return False


class Capture:
    """A local ntfy stand-in: one route, records every push it receives."""

    def __init__(self) -> None:
        """Bind an ephemeral port and serve in a daemon thread."""
        capture = self
        self.received: list[dict[str, str]] = []

        class Handler(http.server.BaseHTTPRequestHandler):
            """Answer pushes with 200 and remember them."""

            def do_POST(self) -> None:
                """Store the title and body, answer 200."""
                length = int(self.headers.get("Content-Length", "0") or 0)
                body = self.rfile.read(length).decode("utf-8", "replace")
                capture.received.append({"title": self.headers.get("Title") or "",
                                         "body": body})
                self.send_response(200)
                self.end_headers()

            def log_message(self, fmt: str, *args: object) -> None:
                """Keep the test output clean."""
                pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def start(self) -> None:
        """Start serving."""
        self.thread.start()

    def stop(self) -> None:
        """Stop serving."""
        self.server.shutdown()
        self.server.server_close()


class NudgeCase(unittest.TestCase):
    """The shared rig: a stand-in server, a fake topic, a fast interval."""

    def setUp(self) -> None:
        """Start the stand-in and point every run at it."""
        self.capture = Capture()
        self.capture.start()
        self.addCleanup(self.capture.stop)
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.config = self.root / "config.env"
        self.config.write_text("NTFY_TOPIC=test-topic\n", encoding="utf-8")
        self.state = self.root / "state"
        self.repo = self.root / REPO
        self.repo.mkdir()

    def env(self, **overrides: str) -> dict[str, str]:
        """The run environment: fast interval, tmp state, the stand-in URL."""
        base = {**os.environ,
                "NUDGE_CONFIG": str(self.config),
                "NTFY_URL": f"http://127.0.0.1:{self.capture.port}",
                "NUDGE_INTERVAL": "1",
                "NUDGE_STATE_DIR": str(self.state)}
        base.update(overrides)
        return base

    def run_nudge(self, *args: str, env: dict[str, str] | None = None,
                  timeout: float = 30) -> subprocess.CompletedProcess:
        """Run the script directly (the exec bit under test)."""
        return subprocess.run([str(NUDGE), *args], env=env or self.env(),
                              cwd=self.repo, capture_output=True, text=True,
                              timeout=timeout, check=False)


class Declines(NudgeCase):
    """No config, no nudge — the decline is loud."""

    def test_missing_config_exits_one(self) -> None:
        """A missing topic exits 1 naming the config it wanted."""
        missing = self.root / "missing.env"
        proc = self.run_nudge(str(self.repo / "e2e.log"), "EXIT:",
                              env=self.env(NUDGE_CONFIG=str(missing)))
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertIn("NTFY_TOPIC", proc.stderr)
        self.assertEqual(self.capture.received, [])


class AtRest(NudgeCase):
    """The sentinel already landed — no watcher, no ping."""

    def test_landed_sentinel_spawns_nothing(self) -> None:
        """A log already carrying the sentinel answers and exits 0."""
        log = self.repo / "e2e.log"
        log.write_text("noise\nEXIT: 0 (green)\n", encoding="utf-8")
        proc = self.run_nudge(str(log), "EXIT:")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("already in", proc.stdout)
        self.assertFalse(self.state.exists())
        time.sleep(0.5)
        self.assertEqual(self.capture.received, [])


class Watch(NudgeCase):
    """The child verb — one unbounded loop, one push, one cleanup."""

    def setUp(self) -> None:
        """Prep the log."""
        super().setUp()
        self.log = self.repo / "e2e.log"
        self.log.write_text("noise\n", encoding="utf-8")
        self.pidfile = self.state / "watch-test.pid"

    def test_pings_once_on_landing(self) -> None:
        """A mid-wait sentinel lands, one push carries the match."""
        timer = threading.Timer(1.5, lambda: self.log.write_text(
            "noise\nEXIT: 0 (green)\n", encoding="utf-8"))
        timer.start()
        self.addCleanup(timer.join)
        proc = self.run_nudge("--watch", str(self.log), "EXIT:", str(self.pidfile))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(self.capture.received), 1, self.capture.received)
        push = self.capture.received[0]
        self.assertIn(REPO, push["title"])
        self.assertIn("EXIT: 0 (green)", push["body"])
        self.assertIn(str(self.log), push["body"])
        self.assertFalse(self.pidfile.exists())

    def test_watch_is_unbounded(self) -> None:
        """No sentinel, no exit — the watch holds, then lands the push."""
        proc = subprocess.Popen([str(NUDGE), "--watch", str(self.log), "EXIT:",
                                 str(self.pidfile)], env=self.env(), cwd=self.repo,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(proc.kill)
        self.assertFalse(wait_until(lambda: bool(self.capture.received), timeout=2.5),
                         "the watcher pushed before any sentinel existed")
        self.log.write_text("noise\nEXIT: 0 (green)\n", encoding="utf-8")
        self.assertTrue(wait_until(lambda: proc.poll() is not None),
                        "the watcher never finished")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(len(self.capture.received), 1)


class Registers(NudgeCase):
    """The registration path — detach, dedupe, one ping."""

    def setUp(self) -> None:
        """Prep the log and the stray-watcher reaper."""
        super().setUp()
        self.log = self.repo / "e2e.log"
        self.log.write_text("noise\n", encoding="utf-8")
        self.addCleanup(self._reap)

    def _reap(self) -> None:
        """Kill any watcher the test left registered."""
        if not self.state.exists():
            return
        for pidfile in self.state.glob("watch-*.pid"):
            pid = pidfile.read_text(encoding="utf-8").strip()
            if pid.isdigit():
                try:
                    os.kill(int(pid), 9)
                except ProcessLookupError:
                    pass

    def test_registration_detaches_and_pings(self) -> None:
        """One registration call returns at once; the watcher pings later."""
        started = time.monotonic()
        proc = self.run_nudge(str(self.log), "EXIT:")
        self.assertLess(time.monotonic() - started, 10)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("watcher pid", proc.stdout)
        time.sleep(0.5)
        self.log.write_text("noise\nEXIT: 0 (green)\n", encoding="utf-8")
        self.assertTrue(wait_until(lambda: len(self.capture.received) == 1),
                        "the watcher never pinged")
        self.assertIn("EXIT: 0 (green)", self.capture.received[0]["body"])

    def test_second_registration_dedupes(self) -> None:
        """A live watcher on the same sentinel answers; only one ping fires."""
        first = self.run_nudge(str(self.log), "EXIT:")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(len(list(self.state.glob("watch-*.pid"))), 1)
        second = self.run_nudge(str(self.log), "EXIT:")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("already watching", second.stdout)
        self.log.write_text("noise\nEXIT: 0 (green)\n", encoding="utf-8")
        self.assertTrue(wait_until(lambda: len(self.capture.received) == 1))
        time.sleep(0.5)
        self.assertEqual(len(self.capture.received), 1, "a second ping fired")


class Usage(unittest.TestCase):
    """The argument guards."""

    def test_missing_args_print_usage(self) -> None:
        """No file/sentinel exits 2 with the usage line."""
        proc = subprocess.run([str(NUDGE)], capture_output=True, text=True,
                              timeout=15, check=False)
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("usage", proc.stderr)


if __name__ == "__main__":
    unittest.main()
