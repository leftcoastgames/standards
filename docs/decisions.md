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
| 2026-12-18 | Caret ranges are the default in every `package.json`; an exact pin needs a documented reason; dependabot is the watcher | staying current is the norm, not a per-repo project |
| 2026-12-18 | Anything an end user does not download alongside the package is a devDependency | `dependencies` is for published packages only |
| 2026-12-18 | Dependabot in every repo — `github-actions` everywhere plus the stack's ecosystem (npm/cargo/pip); no godot ecosystem exists, so engine bumps stay manual until the fleet rolls its own watcher (Renovate `custom.regex` evaluated, not adopted) | one watcher per ecosystem, and an honest note where none exists |
| 2026-12-18 | Documents beyond the memory set are kebab-case `.md`, made as needed (run notes, brainstorms, design spikes); the memory set itself is written for the agents working the repo | the bank stays the bank; ad-hoc docs stay findable |
| 2026-12-18 | Canon docs live in `docs/`; the root keeps entry points only (README, manifests, entry/deploy scripts) | one home for the canon |
| 2026-12-18 | `check` includes the build wherever the stack has one; the universal gate set — a11y lint, credit/license checks, map + comment lint, tests in EVERY repo — is deferred to one future wave | what ships is built from sources; the rest lands deliberately, not piecemeal |
| 2026-12-18 | The contributor guide is fleet law: `standards/templates/CONTRIBUTING.md`; every repo carries a stub linking it (pykrieg's doc ported and generalized) | one guide, linked everywhere |
| 2026-12-18 | CHANGELOG files retire; history is `dev_log.md`'s job; released libraries take release notes from the release workflow (pykrieg's changelog ported to `docs/archive/` + dev_log) | one history home |
| 2026-12-18 | All work rides feature branches and pushes to the branch (§7's environment split); `main` gets branch protection on both remotes (manual pass) | bad pushes cannot break main |
| 2026-12-18 | CI's secrets-scan fetches the shared `.gitleaks.toml` by URL (`GITLEAKS_CONFIG`); the copy-to-root policy retires | one leak config for the pre-commit hook and CI |
| 2026-12-18 | Commit types enumerated and closed: `feat fix docs ci standards tools assets style refactor test chore perf revert` (+ optional scope); a shared `commit-msg` hook enforces it | the prefix law becomes checkable, not vibes |
| 2026-12-18 | Godot tracks the latest stable (caret-style engine updates); streamslop, witchgame, chess-the-rts move to 4.8; cd50 stays 4.5.1 (archived, dead itch target) | engine currency where dependabot cannot watch |
| 2026-12-18 | CI reads node from `.nvmrc` (`node-version-file`) | one node version per repo, one source |
| 2026-12-18 | Obsidian retires everywhere: `.obsidian/` untracked; content stays plain markdown | not the tool for this fleet |
| 2026-12-18 | The space-vector multi-target `deploy.sh` shape is the sanctioned multi-target form — the lib owns the ritual, the wrapper owns transport/targets | sanctioned, not bespoke |
| 2026-12-18 | Releases are CI-driven where a release target exists: pykrieg ✓ (PyPI + GitHub Releases), space-vector next; cd50's itch workflow ships as a commented-out stub (the page is dead) | tags ship; hands don't |
| 2026-12-18 | The collaboration court is github: PRs and issues live there (the public OSS face — the profile counts them); gitea is the private mirror, synced by the merge verb | the portfolio goes public — the history should show, not hide |
| 2026-12-18 | The PR flow is the only door into `main`: feature branch → local check green → PR on github → CI green → rebase-merge → `pr.sh merge` syncs gitea and deletes the branch; protection: github strict for everyone, gitea owner-whitelist | bad pushes cannot break main; a real OSS surface |
| 2026-12-18 | Self-contained agents do all their work locally and push their branch only when told | a push can stall on verification while the human believes the agent is working in the background |
| 2026-12-18 | Activity moves from `current_plan.md` to the issue tracker (github issues per repo — `closes #N` in PR bodies); the bank keeps instructions / decisions / dev_log | one tool for the backlog and the work's history; the bank stops drifting from the tracker |
| 2026-12-18 | CI compute moves to the home lab: github self-hosted runners on the server (gitea-actions full independence stays a later option — the workflow syntax is portable) | actions run on my hardware; the results land on the PRs that gate merges |
| 2026-12-18 | Community files fleet-wide: SECURITY.md, issue templates, PR template; private vulnerability reporting enabled on every repo | the public OSS face reports responsibly |
| 2026-12-18 | Generated artifacts are universally ignored and purged from the working trees; user-local data (archives, plans, installed dependencies) stays | repos never track or carry what a command can regenerate |
| 2026-12-18 | The Python-codebase map generator is canonical (`tools/projectmap_py.py`, promoted from pykrieg); `projectmap_rs.py` grows workspace roots; bespoke mappers retire | one generator per language, md5-tracked |
| 2026-12-18 | Lightweight version tags from the pre-standards era are grandfathered; every tag cut from now on is annotated (§9) | the law binds forward, not backward |
| 2026-12-18 | The dev flow is one-way law: brainstorm docs (unstandardized) → `docs/ROADMAP.md` (standardized skeleton) → feature issues → feature branch → PR → main | every hop from idea to main is checkable; brainstorms stay free |
| 2026-12-18 | `docs/ROADMAP.md` is required in every repo on the templates skeleton; unchecked Now/Next lines must cite an open issue; done lines check off in the closing PR | the map stays honest — health.sh fails drift |
| 2026-12-18 | The flow gate rides every PR: conventional title, kebab-case branch, issue linkage unless `no-issue` (dependabot/github-actions bots exempt) | the PR leg of the flow is mechanical, not vibes |
| 2026-12-18 | `current_plan.md` returns as the retired stub pointing at the repo's tracker (`templates/current_plan-stub.md`) | old references land somewhere true; the bank stays the bank |
| 2026-12-19 | The universal gates land with NO exemptions: every repo declares `gates:` — tests, map, comments, a11y, credits, each `on` or `stub(#N)`; a stub cites its open hand-roll issue; there is no `off` | the ruling's teeth: health.sh fails a stub whose issue closes before the hand-roll lands |
| 2026-12-19 | §2 gains the fifth comment skin (shell: header in the first four lines; `shell_lint.py` audits) and `docs/PROJECT_MAP.md` goes universal (docs_map.py for non-code stacks) | no gate family waits on a stack that lacked tooling yesterday |
| 2026-12-19 | New lane `experimental/` + new mode `mode: experimental` — repos with no specific shape in mind (founding members: streamslop-digging-game, chess-the-rts) | the full flow and every gate still apply; only the lane and the tag are new |
| 2026-12-19 | The godot-version watcher: each godot repo runs a scheduled `godot_watch.py` job that files a godot-bump issue when a newer stable ships; bumps ride the normal flow | closes the one gap dependabot cannot cover; issues are the atoms, so no cross-repo tokens exist |
| 2026-12-19 | Modes are REFERENCE ONLY and do not affect bot behavior in ANY WAY — the permission gates, the flow, and the gate families are identical in every mode; per-repo "standing law" mode text is overridden | the bot acts the same everywhere; the label describes posture for the human, nothing more |
| 2026-12-19 | space-vector's release shape (c16 lands): an annotated `vX.Y.Z` tag ships itself — `release.yml` on the repo's runner mirrors `deploy/` into the live web root via a `/srv/web` bind mount (no ssh, no keys); `deploy.sh` stays as the manual override/rollback; Cloudflare purge + URL verification are part of the release job | the runner lives on the serving host, so the copy IS the deploy; the tag remains the release atom and a plain main merge never deploys |
| 2026-12-19 | The gitea fleet becomes pull mirrors (10m) — re-migrated per repo; `pr.sh merge` pokes the mirror-sync API instead of pushing; gitea branch protection retired (moot on mirrors) | gitea now tracks EVERY github-side change (tags, dependabot, force-pushes) automatically; the mirror was the only way — gitea can't convert an existing repo | EOF
cat >> /home/ssjmarx/projects/standards/docs/dev_log.md << 'EOF'

- **2026-12-19 — the batch (#24, #26, #28)**: #24 settled empirically — the
  probe PR fired `pull_request` CI immediately; pykrieg simply never had a
  PR before (its flow rode the 0.4.0 push branch). #26: all 15 gitea repos
  re-migrated as pull mirrors (rename-old → migrate → parity-verify → old
  deleted); the verb pokes mirror-sync for immediacy. #28: the canonical
  deploy example documents the real contract (repo-keyed shared config,
  godotBin added); health.sh validates every repo example (schema subset +
  placeholder-only).
