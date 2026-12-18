# current_plan.md — standards

## In flight (2026-12-18)

- The 2026-12-18 rulings wave: sixteen rulings are now law (see
  `decisions.md`). The §7 environment-split branch landed first
  (fast-forwarded from `self-contained-agent-branches`); everything
  else rides `rulings-2026-12-18`.
- **R1 — standards (this branch):** the law edits (AGENTS §3/§4/§6/§7/§8,
  LAYOUT universal root + naming law), the new machinery (dependabot
  template, the CONTRIBUTING fleet guide, per-stack gitignore/
  gitattributes sections, the commit-msg hook, this repo's own
  dependabot), the CI edits (gitleaks config by URL, node-version-file,
  setup-python in the godot template), and self-repair (untracked
  `.pyc`s, `__pycache__/` in the universal gitignore, editorconfig
  coverage). Landed; merges and pushes first so every repo's AGENTS.md
  symlink delivers the new law.
- **R2 — the fleet sweep:** one `rulings-2026-12-18` branch per repo,
  one `standards:` commit each, no push until the wave's go:
  carets + devDeps flips (kon-kon, space-vector; blackjacko phaser),
  dependabot files everywhere, the check-verb repairs (kotoralike's
  docs-only copy-paste, kon-kon/cd50 stale refs, sand-game's wrong
  verb, witchgame/cd50 missing verbs, space-vector's unnamed verb,
  streamslop's wrapper), godot 4.8 bumps (streamslop, witchgame,
  chess-the-rts; cd50 stays 4.5.1), docs renames + canon moves
  (pykrieg, media-agent), the obsidian retirement (crossroads,
  kotoralike), pykrieg's CHANGELOG retirement, README credits + H1
  fixes, the `.vscode` unification, master-branch disposal (kon-kon,
  sand-game), cd50's gitignore junk + the commented itch stub,
  node-version-file + CONTRIBUTING stubs everywhere.
- **R3 — health.sh:** extended over the new checks; the tree must end
  CLEAN.
- **R4 — the push wave:** on the human go, repos to both remotes
  (standards already pushed), then the manual branch-protection pass
  (require PR + green CI on `main`, gitea and github).
- Deferred (ruled, not scheduled): the universal gate set — a11y lint,
  credit/license checks, map + comment lint, tests in every repo.
- Future: the fleet's own godot-version watcher (dependabot cannot;
  Renovate `custom.regex` was the evaluated alternative — not adopted).
