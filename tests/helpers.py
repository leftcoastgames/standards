"""Shared fixture helpers: throwaway git repos for the auditor tests."""
import subprocess
import sys
from pathlib import Path


def git_repo(path: Path, files: dict, message: str = "fixture",
             execs: tuple = ()) -> Path:
    """A git repo at path with files committed; execs are chmodded +x first."""
    path.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        target = path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    for name in execs:
        (path / name).chmod(0o755)

    def run(*args: str) -> None:
        subprocess.run(args, cwd=path, check=True, capture_output=True)

    run("git", "init", "-b", "main")
    run("git", "config", "user.name", "fixture")
    run("git", "config", "user.email", "fixture@example.com")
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