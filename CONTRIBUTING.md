# Contributing to standards

The fleet guide lives HERE — [`templates/CONTRIBUTING.md`](templates/CONTRIBUTING.md)
is the guide every other repo stub-links. This repo follows it like the
rest (the law passes its own court first).

Short version: ride a feature branch, `./tools/pr.sh create`, green CI,
`./tools/pr.sh merge`. Law changes are fleet-wide: an edit here reaches
every repo through its `AGENTS.md` symlink — say so in the PR body and
note it in `docs/dev_log.md`.

Repo specifics:

- **Class**: infra — no build, no tests; the gate is the leak scan and
  the conformance check (CI).
- **The dotfiles** at the root mirror `templates/` — reconcile both
  sides in one edit, never fork them.
- **Secrets** (`shared/gitea-token` et al.) live in `~/projects/shared/`
  (chmod 600), never in a repo, never in a log line.