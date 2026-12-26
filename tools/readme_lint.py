#!/usr/bin/env python3
"""readme_lint.py — the README hero-law auditor (#43) with ops classes (#46).
Audits the launch link, the hero block, the required sections, and ops leaks.
--strict exits 1 on required findings; the default is warn-mode until green.
"""
import re
import sys
from pathlib import Path

PITCH_MAX = 120
PITCH_WINDOW = 3
ACTION_WINDOW = 10
STATUS_WINDOW = 15

# genuinely public-facing fleet hosts (#46's exception process): the
# play domain, the docs site, and space-vector's game deployments —
# each publicly reachable by design. Any other dunaway.io shape is
# internal topology and never belongs in a public README.
PUBLIC_HOSTS = {
    "bj21.dunaway.io", "docs.dunaway.io",
    "phix.dunaway.io", "pdef.dunaway.io", "lunp.dunaway.io",
    "cola.dunaway.io", "rego.dunaway.io", "hist.dunaway.io",
}

HEADING = re.compile(r"^(#{1,6})\s")
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
MD_LINK = re.compile(r"\]\(([^)]+)\)")
URL = re.compile(r"https?://[^\s)>\"']+")
STUB = re.compile(r"readme:\s*stub\(#[0-9]+\)")
HEX_ID = re.compile(r"\b[0-9a-f]{32,}\b", re.IGNORECASE)
CRON = re.compile(
    r"(?:\*|[0-9]{1,2}(?:[-,/][0-9]+)*)\s+(?:\*|[0-9]{1,2}(?:[-,/][0-9]+)*)"
    r"\s+(?:\*|[0-9]{1,2}(?:[-,/][0-9]+)*)\s+(?:\*|[0-9]{1,2}(?:[-,/][0-9]+)*)"
    r"\s+(?:\*|[0-9]{1,2}(?:[-,/][0-9]+)*)\s+\S")
DUNAWAY = re.compile(r"\b(?:[A-Za-z0-9-]+\.)+dunaway\.io\b")


CATEGORIES = {"maintenance", "shipped", "in-development", "infrastructure",
              "experimental"}

# The launch-link rule (2026-12-24): only a `shipped` game owes a
# play/store URL; the line counts when it names a launch action or
# points at a store host. Everyone else takes the generic one link.
LAUNCH_WORD = re.compile(
    r"\b(play|steam|store|wishlist|itch|buy|download|get it|available)\b",
    re.IGNORECASE)
LAUNCH_HOSTS = ("store.steampowered.com", ".itch.io")


def class_tokens(root: Path) -> list:
    """The tokens after the class: line, or [] when absent."""
    inst = root / "docs" / "instructions.md"
    try:
        for line in inst.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("class:"):
                return line.split(":", 1)[1].split()
    except OSError:
        pass
    return []


def repo_category(root: Path) -> str:
    """The category token of the class: line, or '' on the legacy form."""
    tokens = class_tokens(root)
    return tokens[0] if tokens and tokens[0] in CATEGORIES else ""


def repo_class(root: Path) -> str:
    """The kind from the class: line's category [kind] form, or a guess."""
    tokens = class_tokens(root)
    if tokens and tokens[0] in CATEGORIES:
        return tokens[1] if len(tokens) > 1 else tokens[0]
    if tokens:
        return tokens[0]
    if (root / "pyproject.toml").exists():
        return "library"
    if (root / "godot" / "project.godot").exists():
        return "game"
    return "docs-only"


def action_ok(lines: list, rclass: str, category: str = "") -> str:
    """Empty when the class's action link sits in the first ten lines."""
    shipped_game = rclass == "game" and category == "shipped"
    for line in lines[:ACTION_WINDOW]:
        has_url = bool(URL.search(line))
        if shipped_game:
            if has_url and (LAUNCH_WORD.search(line)
                            or any(host in line for host in LAUNCH_HOSTS)):
                return ""
        elif rclass == "library":
            if "pip install" in line:
                return ""
        elif has_url or MD_LINK.search(line):
            return ""
    if shipped_game:
        return "no launch link in the first ten lines (a shipped game owes a play/store URL)"
    return f"no {rclass}-class action link in the first ten lines"


def hero_media(lines: list, root: Path) -> tuple:
    """(referenced, exists) — an image line pointing into docs/assets/."""
    for line in lines:
        for _alt, src in IMAGE.findall(line):
            src = src.strip()
            if src.startswith("docs/assets/"):
                return True, (root / src).exists()
    return False, False


def trailing_junk(lines: list) -> str:
    """A finding when the final non-empty line is a stray fragment."""
    last = ""
    for line in reversed(lines):
        if line.strip():
            last = line.strip()
            break
    if not last or len(last) > 60 or last.endswith((".", "!", "?", ")", ">", "`", ":")):
        return ""
    if HEADING.match(last) or last.startswith(("-", "*", "|", ">", "!", "[")):
        return ""
    if URL.search(last):
        return ""
    return f"trailing junk line: {last[:40]}"


def ops_leaks(lines: list) -> list:
    """The #46 classes, one finding per line: hosts, restic ids, cron."""
    hits: list = []
    for number, line in enumerate(lines, 1):
        leaked = False
        for host in DUNAWAY.findall(line):
            if host.lower() not in PUBLIC_HOSTS:
                hits.append(f"{number}: internal dunaway.io host: {host}")
                leaked = True
                break
        if not leaked and HEX_ID.search(line):
            hits.append(f"{number}: restic repository id (long hex)")
        if not leaked and CRON.match(line.strip()):
            hits.append(f"{number}: crontab line")
    return hits


def has_section(lines: list, numbers: list, name: str) -> bool:
    """True when a `## <name>` section heading exists."""
    return any(lines[n - 1].strip().startswith(f"## {name}") for n in numbers)


def main() -> int:
    """Run the audit; print findings; return the exit code."""
    argv = sys.argv[1:]
    root = Path(".")
    strict = False
    i = 0
    while i < len(argv):
        if argv[i] == "--root" and i + 1 < len(argv):
            root = Path(argv[i + 1])
            i += 2
        elif argv[i] == "--strict":
            strict = True
            i += 1
        else:
            i += 1
    readme = root / "README.md"
    if not readme.exists():
        print("README.md: missing — nothing to audit")
        return 1 if strict else 0
    text = readme.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    if STUB.search(text):
        print("readme_lint: stub marker present — content checks skipped "
              "(tracked debt; keep the cited issue open)")
        return 0
    required: list = []
    recommended: list = []
    rclass = repo_class(root)
    category = repo_category(root)
    nonempty = [n for n, line in enumerate(lines, 1) if line.strip()]
    if not nonempty:
        print("README.md: empty")
        return 1 if strict else 0
    first = nonempty[0]
    if not lines[first - 1].startswith("# "):
        required.append(f"{first}: first heading is not an H1")
    pitch = ""
    pitch_line = first
    for n in nonempty[1:PITCH_WINDOW + 2]:
        if HEADING.match(lines[n - 1]) or IMAGE.search(lines[n - 1]):
            break
        pitch, pitch_line = lines[n - 1].strip(), n
        break
    if not pitch:
        required.append(f"{PITCH_WINDOW}: no pitch line within three lines")
    elif len(pitch) > PITCH_MAX:
        required.append(f"{pitch_line}: pitch exceeds {PITCH_MAX} chars ({len(pitch)})")
    act = action_ok(lines, rclass, category)
    if act:
        required.append(f"1-{ACTION_WINDOW}: {act}")
    referenced, exists = hero_media(lines, root)
    if referenced and not exists:
        required.append("hero media referenced but missing on disk (docs/assets/)")
    elif not referenced:
        if rclass == "game":
            required.append("no hero media under docs/assets/ (the game class needs the capture)")
        else:
            recommended.append(f"no hero media under docs/assets/ (recommended for {rclass})")
    if not any(n <= STATUS_WINDOW and lines[n - 1].lstrip().startswith("Status:")
               for n in nonempty):
        recommended.append(f"no Status line within {STATUS_WINDOW} lines (category · state)")
    if not has_section(lines, nonempty, "License"):
        required.append("no '## License' section")
    if not has_section(lines, nonempty, "Credits"):
        required.append("no '## Credits' section")
    junk = trailing_junk(lines)
    if junk:
        required.append(junk)
    required.extend(ops_leaks(lines))
    if not (root / ".readthedocs.yaml").exists():
        recommended.append("no .readthedocs.yaml (the docs-site law, #44)")
    if not re.search(r"readthedocs\.org/projects/", text):
        recommended.append("no RTD docs badge (the docs-site law, #44)")
    if not required and not recommended:
        print("readme_lint: clean — the hero block holds")
        return 0
    for finding in required:
        print(f"README.md:{finding}")
    for finding in recommended:
        print(f"README.md:{finding} [recommended]")
    print(f"readme_lint: {len(required)} required, {len(recommended)} recommended")
    return 1 if (strict and required) else 0


if __name__ == "__main__":
    sys.exit(main())