# standards

This is the repo where I keep all of my repeatable tests and documentation
standards for the Left Coast Games fleet.

Status: infrastructure · the fleet's law repo

[![Documentation Status](https://readthedocs.org/projects/standards-lcg/badge/?version=latest)](https://standards-lcg.readthedocs.io/en/latest/)

## CI/CD

From the repo root:

    gitleaks detect --no-banner --redact
    python3 tools/markdown_lint.py
    python3 tools/docs_map.py --check
    python3 tools/comment_lint.py
    python3 tools/hygiene_lint.py
    python3 tools/readme_lint.py --strict
    python3 -m unittest discover -s tests
    python3 tools/asset_attribution_check.py

PRs run this gate on github, pushes to main run it on the home lab.

## Usage

The single source of truth for every LCG repository: agent law, layout
law, CI, deploy machinery, licenses, and the leak gate.

- `AGENTS.md` the **universal** agent conventions.
- `LAYOUT.md` the folder-layout law (per-stack shapes, naming).
- `.github/workflows/secrets-scan.yml` **reusable** gitleaks workflow
- `.github/workflows/standards-check.yml` **reusable** conformance check
  (required files present).
- `.github/workflows/flow-check.yml` **reusable** dev-flow gate.
- `ci/` per-stack `ci.yml` templates to copy into each repo, plus release
  templates (itch.io, PyPI, GitHub Releases).
- `deploy/` `deploy-lib.sh` deployment script and config template
- `hooks/pre-commit` the gitleaks pre-commit hook; repos set
  `core.hooksPath` here so one hook guards every repo.
- `hooks/commit-msg` the conventional-prefix gate (AGENTS.md §7's
  closed type list).  uses the same shared hooksPath.
- `templates/` the universal dotfiles (`.gitignore`, `.gitattributes`,
  `.editorconfig`), the per-stack gitignore/gitattributes sections
  (`gitignore-node|python|rust|godot`, `gitattributes-godot`),
  `dependabot.yml` (the update-watcher template), `CONTRIBUTING.md`
  (the fleet contributor guide every repo carries verbatim), the ROADMAP
  skeleton and the current_plan stub, the docs-only CI, and the docs
  stubs; the canonical text this repo's own dotfiles mirror.
- `tools/` the canonical map generators (`projectmap.ts` for TS,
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
  drift auditor, `pr.sh` start / create / status / merge; issue-linked \
  ranches; rebase-merge; syncs the gitea mirror), `protect.sh`, the
  branch-protection applier,
  `release.sh` the tag-at-release helper (§9), and `rtd_import.sh`
  the ReadTheDocs verb (list / import / build / badge; the token is at
  `shared/rtd-token`).
- `.gitleaks.toml` the shared leak-config home; the pre-commit hook
  uses it directly, and CI's `secrets-scan` fetches it by URL
  (`GITLEAKS_CONFIG`) one rule set for both gates.
- `licenses/` license texts and the attribution template.

**How a repo adopts the standards**

1. `.clinerules` → symlink `AGENTS.md`; carry `CONTRIBUTING.md` and
   `SECURITY.md` verbatim from `templates/`.
2. `docs/instructions.md` declares the **class**
   (`class: <category> [<kind>]` categories: maintenance, shipped,
   production, infrastructure, experimental; the optional kind is
   `game`, `library`, or `docs-only` it drives the conformance check),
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
   `Closes #N`) → green CI (including the flow gate) → `pr.sh merge`
   rebase-merged, the gitea mirror synced, the branch deleted, the issue
   closed.

## Credits

Third-party assets keep their own license (documented in LICENSE.ASSETS).

AI tooling: [GLM](https://z.ai) by z-ai: code and tooling assistance throughout.

## Licenses

All code is GPL-3.0-or-later.  All creative work made by LCG is CC-BY-SA-4.0.
