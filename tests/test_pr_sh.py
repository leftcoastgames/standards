"""test_pr_sh.py — the merge verb's contract.

Produces: subprocess cases for pr.sh merge — the merged branch is
deleted from the remote, and an already-gone remote branch is tolerated.
Consumes: tools/pr.sh under bash, tests.helpers.git_repo, a stubbed gh
plus curl on PATH, and a local bare remote whose path carries github.com/.
"""
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.helpers import git_repo

PR_SH = Path(__file__).resolve().parents[1] / "tools" / "pr.sh"

STUB_GH = """#!/usr/bin/env bash
if [ -n "${GH_STUB_ARGS:-}" ]; then
  printf '%s\\n' "$*" >> "$GH_STUB_ARGS"
fi
if [ -n "${GH_STUB_STATE:-}" ] && printf '%s' "$*" | grep -q -- '--json mergeable'; then
  n=$(( $(cat "$GH_STUB_STATE" 2>/dev/null || echo 0) + 1 ))
  echo "$n" > "$GH_STUB_STATE"
  if [ "$n" -le "${GH_STUB_UNKNOWN_TIMES:-0}" ]; then
    echo 'UNKNOWN 0'
  else
    echo 'MERGEABLE 0'
  fi
  exit 0
fi
case "$*" in
  *number*) echo 99 ;;
  *create*) echo 'https://github.com/leftcoastgames/work/pull/99' ;;
  *merge*) echo '{"merged": true, "sha": "deadbeef"}' ;;
  *) echo '{}' ;;
esac
"""

STUB_CURL = "#!/usr/bin/env bash\nexit 0\n"


def _bare_origin(tmp: Path) -> Path:
    """A bare origin whose path carries github.com/ for remote detection."""
    origin = (tmp / "github.com" / "leftcoastgames" / "standards.git").resolve()
    origin.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "--bare", "-b", "main", str(origin)],
                   check=True, capture_output=True)
    return origin


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def merge_fixture(tmp: Path, branch: str = "77-fix") -> Path:
    """A work repo on branch with main + branch pushed to the bare origin."""
    origin = _bare_origin(tmp)
    work = git_repo(tmp / "work", {"README.md": "fixture\n"})
    _git(work, "remote", "add", "origin", str(origin))
    _git(work, "push", "-u", "origin", "main")
    _git(work, "checkout", "-b", branch)
    (work / "change.txt").write_text("the change\n", encoding="utf-8")
    _git(work, "add", "-A")
    _git(work, "commit", "-m", branch)
    _git(work, "push", "-u", "origin", branch)
    return work


def run_merge(work: Path, tmp: Path, unknown_times: int = 0,
              budget: int = 60, interval: int = 1) -> subprocess.CompletedProcess:
    """Run pr.sh merge with gh and curl stubbed, HOME pointed at tmp."""
    bin_dir = tmp / "bin"
    bin_dir.mkdir(exist_ok=True)
    stub_gh, stub_curl = bin_dir / "gh", bin_dir / "curl"
    stub_gh.write_text(STUB_GH, encoding="utf-8")
    stub_curl.write_text(STUB_CURL, encoding="utf-8")
    for stub in (stub_gh, stub_curl):
        stub.chmod(0o755)
    env = {
        "PATH": f"{bin_dir}:/usr/bin:/bin:/usr/local/bin",
        "HOME": str(tmp),
        "GIT_AUTHOR_NAME": "fixture", "GIT_AUTHOR_EMAIL": "f@x",
        "GIT_COMMITTER_NAME": "fixture", "GIT_COMMITTER_EMAIL": "f@x",
        "GH_STUB_STATE": str(tmp / "gh_state"),
        "GH_STUB_UNKNOWN_TIMES": str(unknown_times),
        "PR_MERGE_BUDGET": str(budget),
        "PR_MERGE_INTERVAL": str(interval),
    }
    return subprocess.run(["bash", str(PR_SH), "merge"], cwd=work,
                          env=env, capture_output=True, text=True, check=False)


def remote_heads(origin: Path) -> str:
    """The refs the bare origin still serves."""
    proc = subprocess.run(["git", "ls-remote", "--heads", str(origin)],
                          check=True, capture_output=True, text=True)
    return proc.stdout


class Merge(unittest.TestCase):
    """The merge verb: merged branches die everywhere."""

    def test_merge_deletes_the_remote_branch(self) -> None:
        """A successful merge removes the branch from the remote."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            work = merge_fixture(tmp)
            origin = tmp / "github.com" / "leftcoastgames" / "standards.git"
            proc = run_merge(work, tmp)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('"merged": true', proc.stdout)
            self.assertNotIn("77-fix", remote_heads(origin))
            self.assertIn("main", remote_heads(origin))

    def test_merge_tolerates_an_already_gone_remote_branch(self) -> None:
        """A vanished remote ref warns softly instead of failing the verb."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            work = merge_fixture(tmp)
            _git(work, "push", "origin", "--delete", "77-fix")
            proc = run_merge(work, tmp)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("already gone", proc.stdout)


class Preflight(unittest.TestCase):
    """The merge verb waits out the mergeability race (#75)."""

    def test_merge_waits_out_unknown_mergeability(self) -> None:
        """UNKNOWN twice, then MERGEABLE: the verb polls, then merges."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            work = merge_fixture(tmp)
            proc = run_merge(work, tmp, unknown_times=2)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('"merged": true', proc.stdout)
            polls = int((tmp / "gh_state").read_text(encoding="utf-8"))
            self.assertGreaterEqual(polls, 3)

    def test_merge_fails_loudly_when_never_mergeable(self) -> None:
        """A budget spent on UNKNOWN fails with a readable verdict."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            work = merge_fixture(tmp)
            proc = run_merge(work, tmp, unknown_times=9999, budget=2,
                             interval=1)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("never settled", proc.stderr)


def run_create(work: Path, tmp: Path) -> subprocess.CompletedProcess:
    """Run pr.sh create with gh stubbed and its calls recorded."""
    bin_dir = tmp / "bin"
    bin_dir.mkdir(exist_ok=True)
    stub_gh, stub_curl = bin_dir / "gh", bin_dir / "curl"
    stub_gh.write_text(STUB_GH, encoding="utf-8")
    stub_curl.write_text(STUB_CURL, encoding="utf-8")
    for stub in (stub_gh, stub_curl):
        stub.chmod(0o755)
    env = {
        "PATH": f"{bin_dir}:/usr/bin:/bin:/usr/local/bin",
        "HOME": str(tmp),
        "GIT_AUTHOR_NAME": "fixture", "GIT_AUTHOR_EMAIL": "f@x",
        "GIT_COMMITTER_NAME": "fixture", "GIT_COMMITTER_EMAIL": "f@x",
        "GH_STUB_ARGS": str(tmp / "gh_args"),
    }
    return subprocess.run(["bash", str(PR_SH), "create"], cwd=work,
                          env=env, capture_output=True, text=True, check=False)


class Create(unittest.TestCase):
    """The create verb composes the whole body pre-create (#82)."""

    def test_create_composes_the_closes_link_in_the_opened_body(self) -> None:
        """Issue branches pass Closes #N to the create call itself."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            origin = _bare_origin(tmp)
            work = git_repo(tmp / "work", {"README.md": "fixture\n"})
            _git(work, "remote", "add", "origin", str(origin))
            _git(work, "push", "-u", "origin", "main")
            _git(work, "checkout", "-b", "99-fix")
            (work / "change.txt").write_text("the change\n", encoding="utf-8")
            _git(work, "add", "-A")
            _git(work, "commit", "-m", "fix: the change")
            _git(work, "push", "-u", "origin", "99-fix")
            proc = run_create(work, tmp)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            args = (tmp / "gh_args").read_text(encoding="utf-8")
            self.assertIn("pr create", args)
            self.assertIn("Closes #99", args)
            self.assertNotIn("pr edit", args)

    def test_create_skips_the_link_when_the_body_cites_the_issue(self) -> None:
        """A commit body already citing #99 gains no duplicate link."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            origin = _bare_origin(tmp)
            work = git_repo(tmp / "work", {"README.md": "fixture\n"})
            _git(work, "remote", "add", "origin", str(origin))
            _git(work, "push", "-u", "origin", "main")
            _git(work, "checkout", "-b", "99-fix")
            (work / "change.txt").write_text("the change\n", encoding="utf-8")
            _git(work, "add", "-A")
            _git(work, "commit", "-m", "fix: the change", "-m", "addresses #99 directly")
            _git(work, "push", "-u", "origin", "99-fix")
            proc = run_create(work, tmp)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            args = (tmp / "gh_args").read_text(encoding="utf-8")
            self.assertIn("#99", args)
            self.assertNotIn("Closes #99", args)


if __name__ == "__main__":
    unittest.main()