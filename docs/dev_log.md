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