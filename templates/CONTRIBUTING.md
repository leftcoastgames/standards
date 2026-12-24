# Contributing — the Left Coast Games fleet guide

Every LCG repository follows the same law. Repos carry a short
`CONTRIBUTING.md` stub that links here; this file is the guide it points
to. The universal agent conventions live in
[`AGENTS.md`](https://github.com/leftcoastgames/standards/blob/main/AGENTS.md);
a repo's own specifics live in its `docs/instructions.md`.

## Before you write code

1. **Read the bank**: `docs/instructions.md` (the mode, the canon docs,
   the check verb), then `docs/current_plan.md` (this turn), then the
   canon docs it names.
2. **Branch, never main.** Work rides a feature branch (AGENTS.md §9):
   bare `X.Y.Z` for a version branch, kebab-case for an experiment.
   Self-contained agents branch per change and push there; IDE agents
   ask before committing and pushing (§7).
3. **The gate decides.** Run the repo's one `check` verb — nothing
   lands red. CI runs the same gate on every push and PR.

## How to work

- **Conventional commits** (AGENTS.md §7): `feat`, `fix`, `docs`, `ci`,
  `standards`, `tools`, `assets`, `style`, `refactor`, `test`, `chore`,
  `perf`, `revert` — optionally scoped, `fix(deploy):`. One concern per
  commit, subject kept short and human-readable.
- **Small, scoped diffs.** One concern per change; nothing merges
  without the human's go.
- **Dependencies ride carets by default**, and anything not downloaded
  by an end user alongside the package is a devDependency (§7).
  Dependabot watches every ecosystem it covers.
- **Licensing is law**: code GPL-3.0-or-later, self-made assets
  CC-BY-SA-4.0, third-party assets keep their own license (documented
  in `LICENSE.ASSETS` / attribution files). Never relicense
  third-party work.
- **No secrets, ever** (§5): no keys in code, no tokens in scripts, no
  `.env` committed. Gitleaks guards the door (pre-commit + CI).
- **Docstrings are the documentation** (§2): one house style per
  language, audited fleet-wide by `standards/tools/comment_lint.py`
  (and by the repo's map generator).

## Pull requests

1. Branch from `main`; keep the diff scoped to one concern.
2. `check` green locally before you push.
3. CI must be green on the PR; a red gate blocks the merge.
4. Describe what changed and why; link the ruling or plan item when one
   exists.

## Code of conduct

Be constructive, welcoming, and respectful in all interactions.

## Questions

Open an issue at `github.com/leftcoastgames/<repo>`.
