"""stray_audit.py — the committed-accident audit for the fleet.

Produces: a report of tracked-file accidents — 0-byte files (the
declared empties excepted), junk-named root files (single token, no
extension, not one of the conventional root files), bare
placeholder tails on markdown documents (a lone test/TODO line at
the end), and shell scripts whose index mode contradicts their
shebang (the exec bit follows the shebang — #88) — with exit 1
naming each hit, or exit 0 when the tree is clean.
Consumes: `git ls-files` (and `--stage`, for the index modes) under
the audit root (tracked files only — the targets are committed
accidents like chess-the-rts's `bool`, not ignored noise) and the
rule tables below; advisory in standards-check and health.sh until
the fleet sweep lands clean (the compliance model, decisions.md
2026-12-22).
"""
import subprocess
import sys
from pathlib import Path

# files whose job is to be empty — declared, not accidents
# (.gdignore is Godot's editor-ignore marker — the .gitkeep of the engine)
DECLARED_EMPTY = {".gitkeep", "py.typed", ".gdignore"}

# root-level dotless files that are convention, not accidents
CONVENTIONAL_ROOT = {"license", "makefile", "dockerfile", "jenkinsfile",
                     "vagrantfile", "justfile", "taskfile", "configure",
                     "install", "news", "authors", "changes"}

# a lone placeholder token as a markdown tail — the pykrieg `test` case
PLACEHOLDER_TAIL = {"test", "todo", "wip", "fixme", "tbd", "xxx",
                   "placeholder", "asdf", "hmm", "why"}


def tracked_files(root: Path) -> list:
    """Every git-tracked file under the audit root."""
    out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                         capture_output=True, check=True)
    return [name for name in out.stdout.decode().split("\0") if name]


def tracked_modes(root: Path) -> dict:
    """The git index mode per tracked path (100755 or 100644)."""
    out = subprocess.run(["git", "-C", str(root), "ls-files", "--stage", "-z"],
                         capture_output=True, check=True)
    modes: dict = {}
    for entry in out.stdout.decode().split("\0"):
        if not entry:
            continue
        meta, name = entry.split("\t", 1)
        modes[name] = meta.split()[0]
    return modes


def mode_hits(root: Path, modes: dict) -> list:
    """One report line per shell script whose exec bit contradicts its shebang."""
    hits: list = []
    for name, mode in sorted(modes.items()):
        suffix = Path(name).suffix
        if suffix and suffix not in (".sh", ".bash"):
            continue  # the mode law is a shell law (#88)
        try:
            with (root / name).open("r", errors="replace") as handle:
                first = handle.readline()
        except OSError:
            continue  # absent from the working tree is `git status`'s concern
        executable = mode == "100755"
        if first.startswith("#!") and not executable:
            hits.append(f"{name}: shebang without the exec bit (mode {mode}) "
                        "— the documented direct invocation dies on Permission denied")
        elif suffix and executable and not first.startswith("#!"):
            hits.append(f"{name}: exec bit without a shebang (mode {mode}) "
                        "— a sourced library carries neither")
    return hits


def audit(root: Path, files: list) -> list:
    """One report line per committed accident."""
    hits: list = []
    for name in files:
        base = Path(name).name
        if base in DECLARED_EMPTY:
            continue
        path = root / name
        try:
            if path.stat().st_size == 0:
                hits.append(f"{name}: 0-byte tracked file (not a declared empty)")
                continue
        except OSError:
            pass  # absent from the working tree is `git status`'s concern
        if "/" not in name and "." not in base and base.lower() not in CONVENTIONAL_ROOT:
            hits.append(f"{name}: junk-named root file (single token, no extension)")
    for name in files:
        if not name.endswith(".md"):
            continue
        try:
            lines = (root / name).read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for line in reversed(lines):
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.lower() in PLACEHOLDER_TAIL:
                hits.append(f"{name}: trailing placeholder line ('{stripped}')")
            break
    return hits


def main() -> int:
    """Run the audit; print the report; return the exit code."""
    args = sys.argv[1:]
    root = Path.cwd()
    if "--root" in args and args.index("--root") + 1 < len(args):
        root = Path(args[args.index("--root") + 1])
    hits = audit(root, tracked_files(root))
    hits += mode_hits(root, tracked_modes(root))
    if hits:
        print("stray_audit: committed accidents found")
        for hit in hits:
            print(f"  {hit}")
        return 1
    print("stray_audit: clean — no committed accidents")
    return 0


if __name__ == "__main__":
    sys.exit(main())
