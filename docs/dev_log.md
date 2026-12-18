# dev_log.md — standards

Append-only. Dated entries: what changed and why — evidence, not law.

## 2026-12-15 — the law established

- The standards repo born: `AGENTS.md`, `LAYOUT.md`, the reusable CI
  (`secrets-scan`, `standards-check`), the `ci/` templates, `deploy-lib.sh`,
  the gitleaks pre-commit hook, the license texts, `templates/`.

## 2026-12-16 — the five rulings + self-repair

- Rulings landed (see `decisions.md`): the ROADMAP/current_plan split, the
  lowercase kebab-case rename sweep, the `main`-trunk branch model,
  deploy-lib adoption, semver + tags.
- `AGENTS.md`: §1.2 horizon split, §4 deploy-lib mandate, §7 commit
  prefixes, new §9 (branches, versions, tags). `LAYOUT.md`: the docs row
  gains optional `ROADMAP.md`; the naming law is lowercase kebab-case and
  gains the branch/tag line.
- Self-repair: dotfiles reconciled to `templates/` (templates win; the
  editorconfig gains `[Makefile]`), `LICENSE` manifest, the `docs/` memory
  set, this repo's own `ci.yml`, and the class-aware `standards-check.yml`.

## 2026-12-16 — phase-4 prep + the per-repo sweep

- Prep: standards-check reads `mode: archive` (archived game/library repos
  owe the set without the map); deploy-lib gains `itch_push` and
  `config_get_opt`; the gitattributes template gains the normalize-EOL
  comment; the ci-python template documents the one-check-verb convention.
- All 14 project repos committed their conformance work (one commit each;
  pykrieg's on its in-flight `0.4.0` branch): the class line, decisions.md
  where missing, dotfiles re-aligned to the canonical template (godot
  repos keep a tscn/tres/godot/cfg extension section; media-agent keeps
  its `*.svg text`), the secret-law gitignore gaps closed, toolchain pins
  + dependabot in the npm/rust repos, space-vector gained its `check`
  verb, sand-game its `tools/check.sh` + a rust projectmap generator +
  the canonical LICENSE, chess-the-rts its LICENSE.ASSETS (font + atlas
  self-made, icon.svg Godot's MIT default) + rust-toolchain, kon-kon its
  kon-kon identity + one check verb, pykrieg `make check` + ROADMAP →
  docs/ + the mypy.ini fold, and the three deployers now run lib-backed
  wrappers (blackjacko's deploy.ts retired; cd50/space-vector
  lib-converted — `./deploy.sh list` resolves config through the lib).
- The three missing `pre-standardization` tags cut (kotoralike, pixelgame,
  vector-swarm) at their pre-adoption commits, matching the fleet's
  lightweight style.
- Nothing pushed; the wave waits for the human go.

## 2026-12-16 — the environment split in §7

- Ruling (see `decisions.md`): how work reaches git now depends on where
  the agent runs. `AGENTS.md` §7 replaces the one blanket
  "nothing is committed or pushed without a go" with two regimes — a
  self-contained agent (z.ai and the like) creates a new feature branch
  for every change and pushes there; an IDE agent (Cline and the like)
  keeps asking before committing and pushing. §9's first bullet now
  points at §7 so the two sections cannot be read against each other.
- This edit is itself the first work under the rule: it rides the branch
  `self-contained-agent-branches`, not `main`.

## 2026-12-18 — the sixteen rulings wave

- The §7 branch (`self-contained-agent-branches`, e8e3583) was reviewed,
  fast-forwarded into `main`, pushed to gitea and github, and deleted on
  github — both mirrors now carry the environment split.
- Sixteen rulings landed (see `decisions.md`, 2026-12-18): carets +
  devDeps + dependabot everywhere, kebab-case ad-hoc docs + the
  bot-bank split, canon in `docs/`, build in `check` + the deferred
  universal gate, the CONTRIBUTING fleet guide, CHANGELOG retirement,
  the feature-branch push model, the gitleaks CI config, the enumerated
  commit types, godot-4.8 as the engine target, `.nvmrc` in CI, the
  obsidian retirement, the sanctioned multi-target deploy shape, and
  CI-driven releases.
- Law edits: `AGENTS.md` §3 (the build + the deferred gate), §4 (the
  sanctioned multi-target shape), §6 (the bot-bank split + no
  CHANGELOGs), §7 (the closed type list + the dependency law), §8
  (CONTRIBUTING + dependabot join the shape). `LAYOUT.md`: the
  universal-root table gains CONTRIBUTING + dependabot rows and the
  stack-section wording; the naming law gains documents, canon
  placement, and the godot project name.
- New machinery: `templates/dependabot.yml`, `templates/CONTRIBUTING.md`
  (pykrieg's guide generalized), the per-stack `templates/gitignore-*`
  and `gitattributes-godot` sections, `hooks/commit-msg` (the prefix
  gate — fleet-wide through the shared hooksPath), this repo's own
  `.github/dependabot.yml`.
- CI: `secrets-scan.yml` fetches the shared `.gitleaks.toml` by URL so
  CI and the pre-commit hook run the same rules; `ci-ts.yml` reads
  `.nvmrc`; `ci-godot.yml` gains `setup-python`.
- Self-repair: the universal gitignore gains `__pycache__/` (mirrored
  here), the two tracked `.pyc`s untracked, and the editorconfig
  template now covers `.mjs`/`.cjs`/`.html`/`.css`.
