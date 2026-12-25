"""helpers.py — throwaway git repos and runner helpers for the auditor tests.
git_repo commits a file dict (execs chmodded +x first) into a fresh repo.
run_tool and run_sh drive the auditors by subprocess, capturing without failing.
"""
import subprocess
import sys
from pathlib import Path


def git_repo(path: Path, files: dict, message: str = "fixture",
             execs: tuple = (),
             remote: str = "https://github.com/leftcoastgames/fixture") -> Path:
    """A git repo at path with files committed; execs are chmodded +x first.

    Every fixture carries an origin remote — release and protection resolve
    their slugs from it (#101); pass remote=None for a remote-less repo."""
    path.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        target = path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    for name in execs:
        (path / name).chmod(0o755)

    def run(*args: str) -> None:
        """Run one git argument list in the fixture repo."""
        subprocess.run(args, cwd=path, check=True, capture_output=True)

    run("git", "init", "-b", "main")
    run("git", "config", "user.name", "fixture")
    run("git", "config", "user.email", "fixture@example.com")
    if remote:
        run("git", "remote", "add", "origin", remote)
    run("git", "add", "-A")
    run("git", "commit", "-m", message)
    return path


def run_tool(script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    """Run a python auditor script in cwd; capture without failing."""
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=cwd, capture_output=True, text=True, check=False)


def run_sh(script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    """Run a shell auditor script with bash in cwd; capture without failing."""
    return subprocess.run(
        ["bash", str(script), *args],
        cwd=cwd, capture_output=True, text=True, check=False)