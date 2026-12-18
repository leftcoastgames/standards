# LAYOUT.md — Repository Layout Law

Every repo follows the shape for its stack. No exceptions, including
monorepos (the monorepo pattern IS part of the law) and archives.

## Universal root (every repo)

| Entry | Law |
|:---|:---|
| `AGENTS.md` | symlink → `../../standards/AGENTS.md` (vendored copy only when a fork leaves the projects tree) |
| `.clinerules` | symlink → `AGENTS.md` (the Cline entry point) |
| `CONTRIBUTING.md` | a stub linking the fleet guide, `standards/templates/CONTRIBUTING.md` |
| `SECURITY.md` | from `standards/templates/SECURITY.md` — private vulnerability reporting, never public issues |
| `LICENSE` | GPL-3.0-or-later (code-bearing repos) or CC-BY-SA-4.0 (docs/asset-only repos) |
| `LICENSE.ASSETS` | required when the repo ships self-made assets; CC-BY-SA-4.0 + attribution table for third-party |
| `README.md` | title, one-paragraph pitch, play/use link, build + check commands, license section, credits |
| `.gitignore` | the universal template (`templates/gitignore`) + the stack's section (`templates/gitignore-<stack>`); always ignores `deploy.local.json`, `.env`, build output |
| `.gitattributes` | the universal template + the stack's section (eol, lfs where used) |
| `.editorconfig` | the one true whitespace law |
| `docs/` | `instructions.md` (mode + canon + check command) · `dev_log.md` · `decisions.md` · `ROADMAP.md` (the standardized skeleton — `templates/ROADMAP.md`; unchecked Now/Next lines cite open issues) · `current_plan.md` (the retired stub pointing at the tracker — `templates/current_plan-stub.md`) · `PROJECT_MAP.md` (generated) · `archive/` — the canon lives here; activity lives in the issue tracker (github issues); other docs kebab-case (naming law) |
| `.github/workflows/` | `ci.yml` (stack gates + secrets-scan + standards-check + flow-check) · `release.yml` where releases exist |
| `.github/pull_request_template.md` + `.github/ISSUE_TEMPLATE/` | from `standards/templates/` — the PR gate checklist and the bug/feature forms |
| `.clineignore` | the universal base (`templates/clineignore`) + the repo's stack noise |
| `.github/dependabot.yml` | `github-actions` entry everywhere + the stack's ecosystem (`templates/dependabot.yml`); there is no godot ecosystem — engine bumps are manual |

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
