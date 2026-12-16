# decisions.md — standards

Rulings with dates and the why. Append-only; supersessions noted inline.

| Date | Decision | Why |
|:---|:---|:---|
| 2026-12-15 | Adopt the shared LCG standards | one law across every repo; the portfolio goes public |
| 2026-12-16 | `ROADMAP.md` = the long-term roadmap; `current_plan.md` = this turn and maybe the next | the two docs kept colliding; each owns one horizon |
| 2026-12-16 | Every repo lowercase kebab-case; local folders follow the remotes (`CD50`→`cd50`, `SPACE_VECTOR`→`space-vector`, `Vector-Swarm`→`vector-swarm`, `chess_the_rts`→`chess-the-rts`, `knkn`→`kon-kon`, `left_coast_games_media_agent`→`left-coast-games-media-agent`) | one naming law; the remotes are already renamed |
| 2026-12-16 | `main` is the trunk; the feature-branch model for all future updates | one branch law; pykrieg's in-flight `0.4.0` rides until it merges |
| 2026-12-16 | Adopt `deploy-lib.sh` in every repo that deploys | the ritual is a library; bespoke deploy scripts retire |
| 2026-12-16 | Semver with `vX.Y.Z` tags; each version gets a feature branch merged when complete; experimental branches need no version commitment | versions become milestones, not vibes |
| 2026-12-16 | Self-contained agents (z.ai and the like) create a new feature branch for every change and push to it; IDE agents (the Cline plugin and the like) keep ask-before-commit-and-push | unsupervised work stays separate from the rest of the repo, while the model still gets to do its work |
