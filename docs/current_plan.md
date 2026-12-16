# current_plan.md — standards

## In flight (2026-12-16)

- The §7 environment split (self-contained agents branch per change; IDE
  agents ask first) is committed on `self-contained-agent-branches` and
  waits for review and the merge to `main`. Every repo picks it up
  through its `AGENTS.md` symlink the moment it lands.
- Pykrieg 0.4.0 phase 2 rides its own feature branch under the new rule.
- Phase 4 LANDED (local commits, unpushed): every repo carries the class
  line, the docs/ memory set is whole, the check verb is real everywhere
  (space-vector's new `check`; sand-game's `tools/check.sh`; pykrieg's
  `make check` on the 0.4.0 branch), the deploy-lib adoption is done
  (blackjacko/cd50/space-vector wrappers; itch_push + config_get_opt added
  to the lib), dotfiles re-aligned, node/rust toolchain pins + dependabot
  in the npm/rust repos, the secret-law gitignore gaps closed, and the
  three missing `pre-standardization` tags cut.
- Phase 5 (the deferred items) is next: 5A standards additions
  (health.sh, .gitleaks.toml, clineignore template, gitignore
  settings.json flip, README License check, canonical map generators),
  5B generator adoption, 5C content/layout sweep (blackjacko card-images
  snake-case + dedupe, vector-swarm design-docs, pixelgame docs moves,
  crossroads scripts/, witchgame cache cleanup), 5D platform sweep.
- The push wave waits for the human go: standards first, then repos.
- Post-merge TODO: drop pykrieg's extra ci.yml branch trigger when 0.4.0
  merges.
