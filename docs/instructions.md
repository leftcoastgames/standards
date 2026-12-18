# instructions.md — Agent Rules for the standards repository

**mode: build**

class: infra

The universal law lives in `AGENTS.md` — this repo owns the source. This
file adds the standards repo's specifics. (The `class:` line above is
machine-read by the conformance check: `infra` repos owe the universal
`docs/` set only — no `PROJECT_MAP.md`.)

## Canon

- `AGENTS.md` + `LAYOUT.md` — the law itself; edits here propagate to every
  repo by symlink. Edit HERE, never in a repo.
- `README.md` — the tour and the adoption ritual.
- `docs/ROADMAP.md` — this repo's own map (the deferred fleet work); the
  tracker holds the atoms: #5, #6, #20–#24, #26–#28.

## The check verb

Law repo: no build, no tests. The gate is the leak scan plus the
conformance loop:

    gitleaks detect --no-banner --redact

The conformance check (`.github/workflows/standards-check.yml`) also runs
in CI against this repo's own tree — the law must pass its own court first.

## Repo-specific laws

- The dotfiles at this repo's root are copies of `templates/` — reconcile
  both sides in one edit; never fork them.
- The reusable workflows in `.github/workflows/` are called by every repo:
  a change here is fleet-wide. Record it in `docs/dev_log.md`.