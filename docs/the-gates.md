# the-gates.md — the law has teeth

Law that isn't checked is a suggestion. Every rule in
[the law](the-law.md) that can be verified mechanically is verified by
a tool, and the tools run the same way everywhere: locally before a
commit, and in CI on every push and pull request.

## One check verb

Every repo exposes exactly one command — `npm run check`,
`./tools/check.sh`, or `make check`, named in that repo's
instructions — that runs the whole gate: typecheck, lint, tests, the
build, the map and comment audits. A thing is not done until `check`
is green. "It works on my machine" is not a verdict.

The check runs **five gate families** in every repo, with no
exemptions: tests, map, comments, a11y, and credits. Each family is
either `on` or an honest stub citing the open issue that will hand-roll
it — there is no `off`.

## The shared auditors

The auditing tools live in one place — the `standards` repo — and every
repo runs the same copies via reusable workflows:

- **standards-check** — layout conformance: required files, the gate
  manifest, plus the hygiene lint (no tracked junk, no machine shapes
  in content).
- **flow-check** — the PR shape: a conventional commit-style title, a
  kebab-case branch name, and a linked issue in the body.
- **secrets-scan** — the leak gate (gitleaks), the same rule set as the
  pre-commit hook.

Because the checks are reusable workflows called from one repo, a fix
to an auditor fixes it for the whole fleet in one merge.

## Branch protection

`main` is the trunk and stays green. All work rides a feature branch;
the pull request is the only door in — pushed, CI green, rebase-merged
for linear history. No one, including the owner, pushes to `main`
directly.

## The compliance model

A new fleet-wide check never lands strict on day one. It lands
**advisory** (a warning in the local tree auditor, a non-blocking step
in CI) while a sweep files one issue per failing repo; the flip to
strict is a deliberate later commit once the fleet reports clean.
That model exists because the alternative was learned the hard way: a
hard landing reddens every repo's required checks in one merge, and a
red main blocks all other work. The sweep is a verb —
`standards/tools/sweep.py` walks the tree and keeps one issue open
per failing repo and wave.

## The local mirror of the gate

`standards/tools/health.sh` walks the entire projects tree and
reports drift per repo — naming, remotes, symlinks, dotfiles, the
gate manifest, and the advisory checks. It is the same law, checked
from the other end: not "does this PR pass" but "has any repo
drifted."
