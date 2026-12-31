# LAYOUT.md — Repository Layout Law

Every repo follows the shape for its stack. No exceptions, including
monorepos (the monorepo pattern IS part of the law) and archives.

## Universal root (every repo)

| Entry | Law |
|:---|:---|
| `AGENTS.md` | symlink → `../standards/AGENTS.md` (vendored copy only when a fork leaves the projects tree) |
| `.clinerules` | symlink → `AGENTS.md` (the Cline entry point) |
| `CONTRIBUTING.md` | a stub linking the fleet guide, `standards/templates/CONTRIBUTING.md` |
| `SECURITY.md` | from `standards/templates/SECURITY.md` — private vulnerability reporting, never public issues |
| `LICENSE` | GPL-3.0-or-later (code-bearing repos) or CC-BY-SA-4.0 (docs/asset-only repos) |
| `LICENSE.ASSETS` | required when the repo ships self-made assets; CC-BY-SA-4.0 + attribution table for third-party |
| `README.md` | the hero block (`templates/README.md`): H1 + pitch ≤120 chars, hero media under `docs/assets/` (games), exactly one action link in the first ten lines (shipped games: a play/store link — Steam, itch, or the play domain; libraries: `pip install`; everything else — undeployed games included — the one entry link), category+status, check verb, layout, credits, license — `tools/readme_lint.py` audits it (advisory until the fleet lands #43) |
| `.gitignore` | the universal template (`templates/gitignore`) + the stack's section (`templates/gitignore-<stack>`); always ignores `deploy.local.json`, `.env`, build output |
| `.gitattributes` | the universal template + the stack's section (eol, lfs where used) |
| `.editorconfig` | the one true whitespace law |
| `docs/` | `instructions.md` (class + canon + check command) · `dev_log.md` · `decisions.md` · `ROADMAP.md` (the standardized skeleton — `templates/ROADMAP.md`; unchecked Now/Next lines cite open issues) · `current_plan.md` (the retired stub pointing at the tracker — `templates/current_plan-stub.md`) · `PROJECT_MAP.md` (generated) · `archive/` — the canon lives here; activity lives in the issue tracker (github issues); other docs kebab-case (naming law) |
| `.github/workflows/` | `ci.yml` (stack gates + secrets-scan + standards-check + flow-check) · `release.yml` where releases exist |
| `.github/pull_request_template.md` + `.github/ISSUE_TEMPLATE/` | from `standards/templates/` — the PR gate checklist and the bug/feature forms |
| `.clineignore` | the universal base (`templates/clineignore`) + the repo's stack noise |
| `.zai/` | optional, always ignored — where unsupervised-agent patch deliveries land (`<repo>-<issue>-<slug>.patch`, AGENTS.md §7); never tracked |
| `.github/dependabot.yml` | `github-actions` entry everywhere + the stack's ecosystem (`templates/dependabot.yml`); there is no godot ecosystem — engine bumps are manual |
| `.readthedocs.yaml` + `mkdocs.yml` | the docs-site law (#44, RTD everywhere — no exemptions): the scaffold is `templates/readthedocs.yaml` + `templates/mkdocs.yml`; `tools/rtd_import.sh` (list / import / build / badge) is the import verb — the token rides `shared/rtd-token`; `readme_lint.py` audits the pair (advisory until the fleet is green) |

## Stack shapes

**TypeScript web game** (`npm` + vite/vitest)
`src/` · `tests/` · `scripts/` (build, projectmap, deploy) · `public/` ·
`e2e/` (if Playwright) · `package.json` (`check` script mandatory)

**Godot game** — the Godot project always lives in `godot/`
`godot/` (project.godot, scenes/, scripts/, assets/, addons/) ·
`tools/` (projectmap generator, lint scripts) · `docs/` at repo root ·
`deploy.sh` (Godot export + itch/butler or web push)

**Rust** — single crate: `src/` + `Cargo.toml` at root · workspace:
`crates/<name>/` + root `Cargo.toml` · `tools/check.sh` is the gate ·
Godot bridge code (if any) in `godot/`

**Python (library/app)** — src-layout: `src/<package>/` · `tests/` ·
`docs/` · `pyproject.toml` (ruff + mypy config mandatory)

**Multi-game monorepo**
`games/<name>/` per game (sources inside; each game follows its stack shape
within its dir) · `shared/` (shared code) · `tools/` (the build system; the
ONE table of games) · root `package.json` drives all games

**Infra/media** (compose + automation)
`infra/` (compose, .env.example — empty values only) · `brand/` · `media/` ·
`docs/` (runbook, channels, server-notes)

**Docs-only** (design docs, vaults)
content at root or in `docs/` · `tools/` (maintenance scripts, optional) ·
CC-BY-SA-4.0 license · no CI beyond secrets-scan + standards-check

## Naming law

- Repo directory = remote repo name, exactly (lowercase kebab-case).
- Code files: snake_case (GDScript/Python/Rust), camelCase (TS/JS).
- Documents: the memory set's names are fixed — they are written for
  the agents working the repo (AGENTS.md §6). Every other document is
  kebab-case `.md` (`regolith-sortie-test-plan.md`), made as needed —
  a run's notes, a brainstorm, a design spike — never part of the bank.
- Canon lives in `docs/`; the root keeps only the entry points (README,
  the stack manifests, entry/deploy scripts).
- The Godot project name (`project.godot` `config/name`) matches the
  repo identity: lowercase kebab-case.
- One `check` verb everywhere: `npm run check` / `./tools/check.sh` /
  `make check` — defined in `docs/instructions.md`.
- Branches & tags (full law: `AGENTS.md` §9): `main` is the trunk; version
  branches are bare `X.Y.Z`; experimental branches are kebab-case; tags are
  `vX.Y.Z` and must match the manifest version.

## The gate manifest

`docs/instructions.md` declares one `gates:` line — the five families,
each `on` or `stub(#N)` (a stub cites its open hand-roll issue; there
is no `off` — ruled 2026-12-19). standards-check and health.sh enforce
it. The per-stack meanings:

| Family | TS web | Godot | Rust | Python | Docs-only | Infra |
|:---|:---|:---|:---|:---|:---|:---|
| tests | vitest (+playwright where e2e) | headless regression | cargo test | pytest | `markdown_lint.py` | compose config + `bash -n` + smoke |
| map | `projectmap.ts` | `build_project_map.py` | `projectmap_rs.py` | `projectmap_py.py` | `docs_map.py` | `docs_map.py` |
| comments | `comment_lint.py` | `comment_lint.py` | `comment_lint.py` | `comment_lint.py` | `comment_lint.py` | `comment_lint.py` |
| a11y | kit-law lint + axe | `godot_a11y_audit.py` | stub until a surface exists | stub (library) | the markdown a11y rules | stub |
| credits | the credits auditor | `asset_attribution_check.py` | `asset_attribution_check.py` | license metadata | the attribution file | asset check (brand/) |

`docs/PROJECT_MAP.md` is universal — every repo carries a generated
map (the code mappers for code, `docs_map.py` for everything else).
A repo whose manifest stubs `map` owes the map when the hand-roll
lands; until then the stub excuses it.

The comments family audits **every tracked script** (`comment_lint.py`);
the per-stack auditors (the TS docstring audit, the Godot `##` audit,
the Rust `///` audit, ruff + mypy, `shell_lint.py`) stay as the skin
reference and the map generators' strictness (#90).
