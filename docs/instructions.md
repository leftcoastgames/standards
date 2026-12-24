# instructions.md — Agent Rules for the standards repository

class: infrastructure

gates: tests on, map on, comments on, a11y on, credits on

The universal law lives in `AGENTS.md` — this repo owns the source. This
file adds the standards repo's specifics. (The `class:` line above is
machine-read by the conformance check: `infrastructure` repos owe the
universal `docs/` set only — no `PROJECT_MAP.md`.)

## Canon

- `AGENTS.md` + `LAYOUT.md` — the law itself; edits here propagate to every
  repo by symlink. Edit HERE, never in a repo.
- `README.md` — the tour and the adoption ritual.
- `docs/ROADMAP.md` — this repo's own map (the deferred fleet work); the
  tracker holds the atoms: #27, #31, #43–#47.

## The check verb

The law repo's gate is the leak scan plus the conformance loop:

    gitleaks detect --no-banner --redact

plus the fleet tooling run on itself: `python3 tools/markdown_lint.py`
(the docs gate doubles as this repo's a11y lint), `python3
tools/docs_map.py --check` (the map), `python3 tools/comment_lint.py`
(the comment law — every script, strict here), `python3
tools/hygiene_lint.py` (the machine-hygiene
gate — no tracked junk, no machine shapes), `python3
tools/readme_lint.py --strict` (the README hero law — this repo
carries it today; the fleet runs it advisory until green), `python3
tools/stray_audit.py` (the committed-accident gate — 0-byte strays,
junk root names, placeholder tails; this repo runs it strict, the
fleet rides advisory until the sweep lands clean), `python3
-m unittest discover -s tests` (the harness — stdlib unittest, zero
deps; the #31 hand-roll), and
`python3 tools/asset_attribution_check.py` (credits — vacuous here). The conformance check
(`.github/workflows/standards-check.yml`) also runs in CI against this
repo's own tree — the law must pass its own court first.

## Repo-specific laws

- The dotfiles at this repo's root are copies of `templates/` — reconcile
  both sides in one edit; never fork them.
- The `tools/*.py` auditors run through the interpreter (`python3
  tools/<tool>.py`) and carry no exec bit; shell scripts with a shebang
  carry the bit, sourced libraries do not (AGENTS.md §2, ruled
  2026-12-24).
- The fleet sweep is a verb: `python3 tools/sweep.py` (`--dry-run`
  first) walks the projects tree and keeps one issue open per
  non-conforming repo and wave — class, README, comments (#93). A
  deliberate act like `health.sh`, never part of the check verb.
- The reusable workflows in `.github/workflows/` are called by every repo:
  a change here is fleet-wide. Record it in `docs/dev_log.md`.
