"""hygiene_lint.py — the machine-hygiene gate for the fleet.
Scans every tracked file for generated junk and machine shapes, denylist included.
Exit 1 with one line per hit; the gate never scans itself and never echoes a hit.
"""
import re
import subprocess
import sys
from pathlib import Path

# generated junk — no tracked path may match
JUNK = re.compile(r"(\.log$|\.pyc$|(^|/)__pycache__/|(^|/)\.aider)")

# machine shapes — no tracked content may carry them. The full-address
# forms only: a bare "192.168." prefix (a detector string, say) is not
# an address and does not match; a /NN suffix (CIDR notation —
# "100.64.0.0/10" in a pattern table) is network math, not a leak, and
# does not match either. /home/runner and /home/node are published
# image conventions (actions-runner, docker-node) — container-internal
# paths, not this fleet's machines — and are allowed.
#
# The prose shapes are the runbook-leak class: the 2026-12 audits found
# a public repo carrying the host's disk table, privilege map and
# secrets-path signposts as documentation. Each rule below matched
# shipped leak text (audit 2) — mount paths, the docker-group
# privilege, sudo-bypass framing, shell-history pointers, pre-boot
# unlock paths, uid mappings. Generic tech nouns (LUKS, LVM) stay out:
# defensive facts are not reconnaissance.
PATTERNS = [
    ("home-dir path (/home/<user>)",
     re.compile(r"/home/(?!n(?:ode|onroot)(?![A-Za-z0-9_.-])|runner(?![A-Za-z0-9_.-]))[A-Za-z0-9_.-]+")),
    ("tailscale address (100.64.0.0/10)",
     re.compile(r"\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}(?!/\d{1,2})")),
    ("RFC1918 address (10/8)",
     re.compile(r"\b10\.\d{1,3}\.\d{1,3}\.\d{1,3}(?!/\d{1,2})")),
    ("RFC1918 address (172.16/12)",
     re.compile(r"\b172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}(?!/\d{1,2})")),
    ("RFC1918 address (192.168/16)",
     re.compile(r"\b192\.168\.\d{1,3}\.\d{1,3}(?!/\d{1,2})")),
    ("host mount path (/mnt/...)",
     re.compile(r"/mnt/[A-Za-z]")),
    ("docker-group privilege framing",
     re.compile(r"docker group")),
    ("sudo-bypass framing",
     re.compile(r"without sudo")),
    ("shell-history pointer",
     re.compile(r"bash_history")),
    ("pre-boot unlock path (Dropbear)",
     re.compile(r"\bDropbear\b")),
    ("uid mapping to a host account",
     re.compile(r"(?:\b(?:is|as|user)\s+uid[ =]*1000\b|\buid[ =]*1000\b\s*(?:[=→:—]|/))")),
]

DENYLIST = Path.home() / "projects/shared/hygiene-denylist.txt"

# the authorship law (2026-12-26): the em dash is the first detected
# signature of AI-authored text. Advisory while the per-repo authorship
# issues are open; the flip to strict is a later deliberate commit.
# The gate does not scan itself (the rule table IS shape text, the
# docs_map precedent).
EMDASH = "\u2014"

# placeholder carriers are exempt by design: *.example files hold the
# shape with fake values. The lint does not scan itself — its rule
# table IS the shape text (the docs_map/recon_lint precedent).
EXEMPT_MARKER = ".example"


def tracked_files() -> list:
    """List every git-tracked file in the repo."""
    out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True)
    return [name for name in out.stdout.decode().split("\0") if name]


def denylist() -> list:
    """The shared literals, or [] with a warning when the file is absent."""
    try:
        lines = DENYLIST.read_text(encoding="utf-8").splitlines()
    except OSError:
        print(f"WARN: {DENYLIST} not found — the identifier rules are OFF "
              "on this machine; sync shared/ to enable", file=sys.stderr)
        return []
    return [line.strip() for line in lines
            if line.strip() and not line.strip().startswith("#")]


def scan(files: list, deny: list) -> list:
    """One report line per junk path or machine-shape hit."""
    hits: list = []
    me = Path(__file__).resolve()
    for name in files:
        if JUNK.search(name):
            hits.append(f"{name}: generated junk tracked (*.log/__pycache__/*.pyc/.aider*)")
            continue
        if EXEMPT_MARKER in Path(name).name:
            continue
        path = Path(name)
        if name.endswith("tools/hygiene_lint.py"):
            # the gate does not scan itself — its rule table IS the shape
            # text (the docs_map precedent). Filename-based so it holds on
            # CI too, where the workflow checks the gate out under
            # .standards-law/ and the repo carries its own copy.
            continue
        try:
            with open(path, "rb") as fh:
                if b"\0" in fh.read(8192):
                    continue  # binary — content rules are for text; the
                    # junk-path rule above still caught tracked binaries
        except OSError:
            pass
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except FileNotFoundError:
            # a dangling symlink — the law keeps AGENTS.md/.clinerules as
            # intentional dangling links on fresh clones; nothing to scan
            continue
        except OSError as exc:
            hits.append(f"{name}: unreadable ({exc})")
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            for label, pattern in PATTERNS:
                if pattern.search(line):
                    hits.append(f"{name}:{number}: {label}")
            for literal in deny:
                # word-boundary match: a machine-name fragment must not
                # fire inside a longer word, while a path-embedded literal
                # still matches on the punctuation boundary
                if re.search(r"(?<![A-Za-z0-9_])" + re.escape(literal) + r"(?![A-Za-z0-9_])", line):
                    hits.append(f"{name}:{number}: denylist literal (value withheld)")
    return hits


def emdash_files(files: list) -> list:
    """Tracked text files carrying the em-dash signature (advisory)."""
    flagged: list = []
    for name in files:
        if name.endswith("tools/hygiene_lint.py"):
            continue
        if EXEMPT_MARKER in Path(name).name:
            continue
        try:
            text = Path(name).read_text(encoding="utf-8", errors="replace")
        except (OSError, FileNotFoundError, UnicodeDecodeError):
            continue
        if EMDASH in text:
            flagged.append(name)
    return flagged


def main() -> int:
    """Run the gate; print the report; return the exit code."""
    hits = scan(tracked_files(), denylist())
    if hits:
        print("hygiene_lint: junk or machine shapes found")
        for hit in hits:
            print(f"  {hit}")
        return 1
    flagged = emdash_files(tracked_files())
    if flagged:
        print(f"emdashes: advisory ({len(flagged)} file(s) carry the signature; "
              "strict after the authorship issues clear)")
    else:
        print("emdashes: clean")
    print("hygiene_lint: clean — no junk, no machine shapes")
    return 0


if __name__ == "__main__":
    sys.exit(main())