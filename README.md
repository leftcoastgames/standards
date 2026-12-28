# standards — Left Coast Games conventions

Adopt: [AGENTS.md](AGENTS.md) is the law; every other file here serves
it. New to the fleet? [The standards story](docs/the-law.md) explains
how seventeen repos run on one law file: [the law](docs/the-law.md) ·
[the gates](docs/the-gates.md) · [the machinery](docs/the-machinery.md).

Status: infrastructure · the fleet's law repo

[![Documentation Status](https://readthedocs.org/projects/standards-lcg/badge/?version=latest)](https://standards-lcg.readthedocs.io/en/latest/)

## CI/CD

The gate is the leak scan plus the conformance check; both run on every
PR, and the push-to-main CI rides the self-hosted runner (home-lab).

## Usage

The single source of truth for every LCG repository: agent law, layout
law, CI, deploy machinery, licenses, and the leak gate.

- `AGENTS.md` — the universal agent conventions. **One file, every repo**:
  each repo's `.clinerules` is a symlink to this file
  (`../standards/AGENTS.md`), so an edit here updates everything.
- `LAYOUT.md` — the folder-layout law (per-stack shapes, naming).
- `.github/workflows/secrets-scan.yml` — **reusable** gitleaks workflow;
  every repo calls it. This is the universal leak gate.
- `.github/workflows/standards-check.yml` — **reusable** conformance check
  (required files present).
- `.github/workflows/flow-check.yml` — **reusable** dev-flow gate: the PR
  title law (§7), the branch law (§9), and issue linkage (the `no-issue`
  label waives; bots exempt).
- `ci/` — per-stack `ci.yml` templates to copy into each repo, plus release
  templates (itch.io, PyPI, GitHub Releases).
- `deploy/` — `deploy-lib.sh` (the deploy ritual as a library) and the
  `deploy.local.json` schema.
- `hooks/pre-commit` — the gitleaks pre-commit hook; repos set
  `core.hooksPath` here so one hook guards every repo.
- `hooks/commit-msg` — the conventional-prefix gate (AGENTS.md §7's
  closed type list); rides the same shared hooksPath.
- `templates/` — the universal dotfiles (`.gitignore`, `.gitattributes`,
  `.editorconfig`), the per-stack gitignore/gitattributes sections
  (`gitignore-node|python|rust|godot`, `gitattributes-godot`),
  `dependabot.yml` (the update-watcher template), `CONTRIBUTING.md`
  (the fleet contributor guide every repo carries verbatim), the ROADMAP
  skeleton and the current_plan stub, the docs-only CI, and the docs
  stubs; the canonical text this repo's own dotfiles mirror.
- `tools/` — the canonical map generators (`projectmap.ts` for TS,
  `build_project_map.py` for GDScript with `--project-dir/--skip/--palette`,
  `projectmap_rs.py` for Rust with `--roots/--title/--audit/--check`,
  `projectmap_py.py` for Python codebases, `projectmap_mjs.mjs` for the
  mixed Rust+GDScript workspace),
  `kebab_docs.py` (the doc rename + wikilink-relink migration tool),
  `comment_lint.py` (the comment-law auditor: every tracked script,
  any language, #90), `vendor.sh` (the re-vendor verb: refreshes the
  copies repos carry of the canonical tools; `--check` reports drift),
  `sweep.py` (the fleet sweep: one issue per
  non-conforming repo and wave, #93), `health.sh`, the tree-wide
  drift auditor, `pr.sh` — the one PR verb
  (start / create / status / merge; issue-linked branches; rebase-merge;
  syncs the gitea mirror), `protect.sh`, the branch-protection applier,
  `release.sh` — the tag-at-release helper (§9), and `rtd_import.sh` —
  the ReadTheDocs verb (list / import / build / badge; the token rides
  `shared/rtd-token`).
- `.gitleaks.toml` — the shared leak-config home; the pre-commit hook
  uses it directly, and CI's `secrets-scan` fetches it by URL
  (`GITLEAKS_CONFIG`) — one rule set for both gates.
- `licenses/` — license texts and the attribution template.

**How a repo adopts the standards**

1. `.clinerules` → symlink `AGENTS.md`; carry `CONTRIBUTING.md` and
   `SECURITY.md` verbatim from `templates/`.
2. `docs/instructions.md` declares the **class**
   (`class: <category> [<kind>]` — categories: maintenance, shipped,
   production, infrastructure, experimental; the optional kind is
   `game`, `library`, or `docs-only` — it drives the conformance check),
   the canon docs, and the `check` verb.
3. Start the dotfiles from `templates/` (plus the stack's gitignore/
   gitattributes section); copy the stack's `ci/ci-<stack>.yml` to
   `.github/workflows/ci.yml`; `.github/dependabot.yml` from
   `templates/dependabot.yml`.
4. `git config core.hooksPath ../standards/hooks`
5. `LICENSE` (+ `LICENSE.ASSETS` for game repos) per the licensing law;
   the `docs/` memory set per `LAYOUT.md`.
6. Branches & tags per `AGENTS.md` §9 (`main` is the trunk; `X.Y.Z` version
   branches; `vX.Y.Z` tags matching the manifest).
7. Deploying repos: a thin `deploy.sh` sourcing `deploy/deploy-lib.sh`;
   config in `deploy.local.example.json` (committed, empty) +
   `~/projects/shared/deploy.local.json` (real values, never committed).
8. **Everything lands through the dev flow** (AGENTS.md §7/§9): brainstorm
   → `docs/ROADMAP.md` → an issue → `standards/tools/pr.sh start <issue>`
   → commit on the linked branch → `pr.sh create` (the body carries
   `Closes #N`) → green CI (including the flow gate) → `pr.sh merge` —
   rebase-merged, the gitea mirror synced, the branch deleted, the issue
   closed.

## Credits

The law, the workflows, and the tooling are self-made. Third-party
tools (gitleaks) keep their own licenses and ride as external
binaries: never vendored, never forked into a repo.

## Licenses

All code is GPL-3.0-or-later.  All creative work made by LCG is CC-BY-SA-4.0.