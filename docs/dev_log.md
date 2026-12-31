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

## 2026-12-18 — the collaboration law (the PR flow + issues)

- The collaboration court moved to github: PRs and issues live there so
  the public profile carries the history; gitea is the private mirror,
  synced by `standards/tools/pr.sh merge` (ssh, no token in the flow).
- `AGENTS.md`: §7's self-contained clause now says **work locally, push
  the branch only when told** (a push can stall on verification while
  the human thinks the agent is running); §7/§9 gain the PR flow — the
  PR is the only door into `main` (branch → check green → PR on github
  → CI green → rebase-merge → the verb syncs gitea; protection on both
  remotes); §1's boot order reads the issue tracker instead of
  `current_plan.md`; §6's memory duty sends activity to issues; §8's
  shape drops the file.
- **`current_plan.md` retires fleet-wide** — the plan's open items
  become labeled issues on this repo (the deferred universal gates, the
  homelab runner, the godot watcher, the wave itself);
  `templates/current_plan-stub.md` deleted; `LAYOUT.md` docs row and
  `health.sh` / `standards-check.yml` stop requiring the file.
- New tools: `tools/pr.sh` (create / status / merge — the one PR verb;
  rebase-merge; syncs the gitea mirror; the gitea token never enters
  the flow) and `tools/protect.sh` (github strict + gitea
  owner-whitelist, all 15 repos).
- The 14 pending rulings branches merge as the first PR wave under this
  law; the homelab runner (self-hosted github runners on the server)
  follows as its own wave.

## 2026-12-18 — the D-list wave (community files, generators, artifacts)

- **Generated artifacts are universally ignored**: the universal
  gitignore gains `*.log`, `nohup.out`, `.coverage*`, `coverage.xml`;
  the node section gains `playwright-report/`, `test-results/`,
  `axe-report/`. Local regenerable artifacts (reports, caches, aider
  histories) were purged from the working trees; user-local data
  (archives, plans, `experimental/`, installed dependencies) was left.
- **Community files fleet-wide**: `templates/SECURITY.md` (private
  vulnerability reporting + corey@dunaway.io), `ISSUE_TEMPLATE/`
  (bug/feature forms), `PULL_REQUEST_TEMPLATE.md` (the gate checklist).
  Private vulnerability reporting is enabled on all 15 repos via the
  API. `health.sh` + `standards-check.yml` require the new files.
- **Generators**: pykrieg's ast-based mapper promoted to
  `tools/projectmap_py.py` (the Python-codebase generator);
  `projectmap_rs.py` extended with `--roots/--title/--audit/--check`
  (byte-identical output for sand-game — verified fresh) so chess's
  workspace swaps off its bespoke `projectmap.mjs`;
  `tools/kebab_docs.py` added — the doc rename + wikilink-relink
  migration tool (kotoralike's 92 files).
- **The tag-style note (the law's grace):** the lightweight version
  tags inherited from the pre-standards era (blackjacko v0.2.0–v0.4.0,
  streamslop v0.0.2, and every `pre-standardization` tag) are
  grandfathered — §9's annotated-tag rule binds all tags cut from now
  on. `health.sh` reports them as warnings, not failures.
- The D-list close-out: `.clineignore` everywhere, blackjacko's
  evidence consolidated into `docs/evidence/`, crossroads' `scripts/`
  becomes `tools/`, streamslop's README H1 carries the repo identity,
  cd50 moves to Godot 4.8, kotoralike's vault sections go kebab with
  relinked content, pykrieg's zombie workflow registrations disabled
  and its local venv rebuilt.

## 2026-12-18 — the flow wave: the ROADMAP law + the flow gate

- Ruling (see `decisions.md`): the dev flow is a one-way street —
  brainstorm docs (unstandardized, kebab-case, made as needed) →
  `docs/ROADMAP.md` (the standardized Now/Next/Later skeleton,
  `templates/ROADMAP.md`) → feature issues → feature branch
  (`pr.sh start <issue>`) → PR → main.
- `ROADMAP.md` required in every repo; unchecked Now/Next lines cite an
  open issue and health.sh fails drift; done lines check off in the
  closing PR. `current_plan.md` returns as the retired stub pointing at
  the tracker (`templates/current_plan-stub.md`) — old references stay true.
- `.github/workflows/flow-check.yml` — the PR gate: the §7 title law, the
  §9 branch law, issue linkage unless the `no-issue` label; dependabot and
  github-actions bots exempt. The ci templates gain the `flow` job;
  `protect.sh` gains `flow / gate` (applied after the fleet wave wires it).
- `pr.sh start <issue#>` opens an issue as a Development-linked branch;
  `pr.sh create` appends `Closes #N` to issue-opened branches.
- Practice what the law preaches: standards' own deferred backlog now
  lives in issues #20–#28 and this repo's `docs/ROADMAP.md` (#5 and #6
  were already tracked). #25 closed on arrival — the work was already
  done in the D-list wave.

## 2026-12-19 — wave 2 complete: the fleet migrated

- All 15 repos carry the skeleton: `docs/ROADMAP.md` (Now/Next/Later)
  and the retired `docs/current_plan.md` stub pointing at the tracker.
  The long plans found homes: blackjacko's ladder is authoritative
  again inside its ROADMAP; streamslop's ladder gained the skeleton;
  witchgame's labs became issues #6/#7/#8; cd50's V2-port plan retired
  verbatim to `docs/archive/` (mode: archive, no work issues); kon-kon
  filed its curriculum threads (#11–#14) under the retention law
  (the old plan verbatim in `docs/archive/`); chess's session log lives
  in the dev_log (0.18–0.27) with the open threads as #6/#7; sand-game's
  AI-summarized plan became the brainstorm doc
  `docs/graviton-vector-directions.md` + issue #9; media-agent's
  170-line checklist distilled into 12 issues (#6–#17) across
  Now/Next/Later; space-vector's release decision is issue #7.
- Every ci.yml wired to the flow gate; `protect.sh` flipped
  `flow / gate` to required on all 15 repos (the context name verified
  from kon-kon's PR #15 before the flip). First-day gate stats: the
  flow job runs in ~4s, catches lawless titles/branches/issue-less PRs.
- pykrieg rode `0.4.0` per its version law (no PR; the push trigger
  ran its gates). kon-kon's ci wiring was a directed override of its
  bank-only file rule (§2) — recorded in that repo's dev_log.
- chess's check ran 21m39s on the runners — the fleet's longest gate,
  working as designed.

## 2026-12-19 — the universal gates wave opens

- Ruling absorbed (see `decisions.md`): NO exemptions — every repo
  runs all five families, `on` or `stub(#N)`; a stub cites its open
  hand-roll issue and health.sh fails the citation once it closes.
  §2 gains the shell skin; `docs/PROJECT_MAP.md` goes universal.
- Five shared auditors ship in `tools/`: `markdown_lint.py` (naming,
  links, a11y, structure), `docs_map.py` (the non-code map),
  `asset_attribution_check.py` (the generic credits gate),
  `godot_a11y_audit.py` (the tscn Control audit — dogfooded clean on
  streamslop's 5 and witchgame's 10 scenes), `shell_lint.py`
  (header + bash -n — dogfooded: deploy-lib.sh's sourced-library
  shape is now legal).
- standards declares its own manifest (`tests stub(#31)` — the harness
  hand-roll) and generates its PROJECT_MAP. The wave: docs ×4 first,
  then the build-mode repos, smallest to largest. #5 closes when every
  manifest is complete and clean.

## 2026-12-19 — the universal gates land (issue #5)

- The `gates:` manifest is fleet-complete: all 15 repos declare the
  five families, each `on` or `stub(#N)`. No exemptions — the
  learning and archive repos carry honest stubs with tracked
  hand-rolls (kon-kon #16/#17, sand-game #13/#14, cd50 #6/#7/#8/#9,
  pykrieg #3, space-vector #11/#12/#13/#15, chess #9, witchgame #10,
  streamslop #8, media-agent #19, standards #31).
- Real gates gained this wave: space-vector's check carries the
  audit + the simtrace baseline (the devkit harnesses stub at #15 —
  playwright + build-order); streamslop grew its first headless
  smoke (`godot/smoke.gd`, SMOKE OK in CI); the docs-only four run
  the markdown gate (crossroads' 103 spaced filenames renamed via
  `kebab_docs.py`); media-agent's brand ledger documents 104 assets;
  witchgame's ledger covers the witch sheets + placeholders; chess
  and sand-game run the attribution check (sand-game's Roboto font
  documented Apache-2.0); kon-kon's credits stub exists because the
  gate WORKS — it found four unattributed placeholder assets (#17,
  the owner's facts).
- Determinism lessons (fixed in the auditors): docs_map and
  markdown_lint never resolve the law symlinks (they dangle on fresh
  clones); docs_map never lists itself; kebab_docs' canonical set
  mirrors markdown_lint's. The map requirement respects `map stub`.
- health.sh: CLEAN with the manifest checks live.





## 2026-12-19 - the godot-version watcher lands (issue #6)

- Dependabot has no godot ecosystem, so the fleet grew its own:
  `tools/godot_watch.py` runs as the scheduled job (Mondays 06:45 UTC)
  in each godot repo's ci.yml - compare the pinned engine version with
  the latest stable, file a godot-bump issue when a newer one ships.
  The bump then rides the normal flow (issue -> pr.sh start -> PR ->
  the full gates on the homelab runners).
- Design note: the watcher opens ISSUES, never PRs - GITHUB_TOKEN
  cannot write across repos (repo-scoped), and a GITHUB_TOKEN-opened
  PR triggers no CI (recursion prevention). Opening issues needs only
  issues:write - no tokens, no secrets, no recursion problems.
- Live proof: dispatched ci.yml on all three godot repos -
  "godot_watch: current - pinned 4.8, latest stable 4.8" from each.
  The forced-target dry run showed the exact issue text it would file.
- Two self-caught fixes along the way: gh inside Actions needs GH_TOKEN
  exported (permissions alone do not authenticate), and health.sh's
  watcher-copy check double-prefixed standards/tools.

## 2026-12-19 — the batch (#24, #26, #28)

- #24 settled empirically — the probe PR fired `pull_request` CI
  immediately; pykrieg simply never had a PR before (its flow rode the
  0.4.0 push branch). #26: all 15 gitea repos re-migrated as pull mirrors
  (rename-old → migrate → parity-verify → old deleted); the verb pokes
  mirror-sync for immediacy. #28: the canonical deploy example documents
  the real contract (repo-keyed shared config, godotBin added); health.sh
  validates every repo example (schema subset + placeholder-only).
  (Recovered today: a stray `cat >>` had written this entry into
  decisions.md's table tail instead of here.)

## 2026-12-20 — github ops ride the per-machine ssh keys

- Ruling (see `decisions.md`): every workstation registers its own
  ed25519 key with the leftcoastgames account; origin remotes carry the
  SSH form and no HTTPS tokens ride git. The laptop key went live
  today — `ssh -T` answers as leftcoastgames and the push path is
  authorized (dry-run verified).
- The laptop fleet sync landed the same day: all 15 repos re-based
  onto the canonical github history (superseded local lines parked on
  `backup/pre-sync-2026-12-20` branches), remotes re-pointed — origin =
  github ssh, gitea = the pull-mirror alias — every tree clean on its
  canonical tip.

## 2026-12-21 — the hygiene gate and the fleet scrub

- The gate (ruling in `decisions.md`): `tools/hygiene_lint.py` rides
  the reusable standards-check workflow, so every repo's CI now fails
  on tracked junk (`*.log`, `__pycache__/`, `*.pyc`, `.aider*`) and on
  machine shapes in tracked content (`/home/<user>` paths, RFC1918 and
  tailscale addresses). Machine identifiers ride
  `shared/hygiene-denylist.txt` — one literal per line, rsynced with
  the rest of shared/; the lint warns loudly when the file is absent
  and never echoes a matched literal.
- The scrub (same day): the fleet's histories were rewritten — the
  username, home-dir paths, the z-ai sandbox paths, the LAN and
  tailscale addresses, the media mount, and the generated blobs (the
  pykrieg debug log, the old `__pycache__` commits) left every repo;
  force-pushed through the protection dance (ruleset off, classic
  protection off, push, both restored); the gitea pull mirrors
  followed. Scope ruling: content and paths only — commit messages and
  author identities stay as written. The runtime seams (space-vector's
  deploy script, media-agent's compose bind, chess's build scripts)
  gain their `${VAR:?}` / script-relative fix-forwards right behind
  the scrub — machine paths read `shared/deploy.local.json`, the
  per-repo `.env`, or `Path(__file__)`, never a hardcoded `/home`.

## 2026-12-22 — the laws-hygiene wave (the profile-audit six)

- #47 the tracker law (§6): a closed label set, imperative + outcome
  titles, sub-issues over bullet epics, duplicates die pointing,
  flagships keep good first issues. space-vector #9 closed as the
  double-submit dupe of #7; good-first-issues live on all five
  flagships (pykrieg #3, space-vector #11, chess-the-rts #9/#14,
  blackjacko #21, standards #54).
- #45 the tag law (§9): tag at release by `tools/release.sh`
  (plan/cut/verify — tag–manifest agreement, dirty-tree and
  existing-tag refusals, CI-driven releases respected, PyPI links).
  pykrieg's history reconstructed: the Dec 21 scrub had wiped every
  `v*` tag while the releases survived — all 11 re-tagged at their
  rewritten commits, the stale draft v0.2.1 deleted, the v0.3.0 notes
  fixed ("shipped to PyPI 2026-01-19; reconstructively tagged
  2026-12-22"), release.yml disabled for the dance and re-enabled.
- #43 the README hero law (the LAYOUT row + `templates/README.md` +
  `tools/readme_lint.py`): H1/pitch/action-link/media/sections/junk
  plus the docs-site pair; advisory fleet-wide per the compliance
  model, strict on standards itself. markdown_lint learned
  html-comment skipping so templates can annotate.
- #46 the disclosure law (§5): public repos publish behavior, not
  runbooks; the ops classes ride readme_lint (internal fleet-domain
  hosts beyond the public allowlist, restic ids, crontab lines —
  RFC1918 stays in hygiene_lint). media-agent #23 enriched with its
  one remaining host (n8n.dunaway.io).
- #44 the docs-site law: ReadTheDocs everywhere, no exceptions
  (ruled; decisions.md) — the scaffold templates + standards' own
  adoption (.readthedocs.yaml, mkdocs.yml, docs/index.md). The RTD
  project imports are the owner-side step.
- #31 the harness: `tests/` — stdlib unittest, zero deps, 27 tests
  across readme_lint, markdown_lint, release.sh, hygiene_lint, and
  docs_map; `gates: tests on`. The stub debt is paid.
- The compliance model (decisions.md): new checks land advisory while
  the sweep files one issue per failing repo — 12 filed (cd50 #12,
  chess-the-rts #17, crossroads #7, kon-kon #20, kotoralike #8,
  pixelgame #7, pykrieg #6, sand-game #17, space-vector #21,
  streamslop #14, vector-swarm #7, witchgame #14) plus the two already
  tracked (media-agent #23, blackjacko #21). The flip to strict is a
  deliberate later commit once the fleet reports clean.
- The RTD import verb: `tools/rtd_import.sh` (list / import / build /
  badge — the token rides `shared/rtd-token`, the API-assigned slug is
  authoritative for badges). standards pilots the import; the other 14
  import as their compliance PRs land the scaffold.

## 2026-12-23 — the fleet glossary

- #54 the glossary lands: `docs/glossary.md` — 16 terms, one line
  each, alphabetical, pointing at the home that carries the full law
  (§ refs into AGENTS.md / LAYOUT.md / decisions.md — it indexes, it
  does not restate). The good-first-issue door stays open per the
  tracker law: the replacement issue carries the terms this page left
  for it (the court, the sweep, the flip).

## 2026-12-23 — the background-wait protocol

- #57 the protocol lands as §7 law: three rules — bounded internal
  loops with early exit (`tools/wait-for.sh <file> <sentinel>
  [budget-seconds]` is the one-liner, `tests/test_wait_for.py` the
  contract), follow-ups chained inside the background job so every
  check-in advances the pipeline, and never two identical calls in a
  row. The founding incident is cited in the law itself: the
  2026-12-22 blackjacko 0.5.0 e2e hunt died to five identical
  `sleep 28; tail` calls; the redesign that saved it is now the fleet
  default.

## 2026-12-23 — the gitea-actions ruling

- #27 evaluated and ruled: github stays the court and the CI plane;
  gitea stays the read-only pull mirror; full independence is a
  rehearsed option with a named trigger (github policy/pricing/access
  forcing the move). The evaluation comment on the issue carries the
  full cost table — the workflow syntax port is the cheap part; the
  real cost is protect.sh, pr.sh's merge verb, dependabot, and the
  public OSS face. The compute was never the question: the runners
  already live on the homelab.

## 2026-12-23 — the stray-file audit

- #67 the committed-accident audit: `tools/stray_audit.py` — 0-byte
  tracked files (`.gitkeep`/`py.typed`/`.gdignore` exempt), junk-named
  root files (single-token, no extension, the conventional set
  excepted), and placeholder tails on markdown documents. Advisory in
  health.sh per the compliance model; standards itself runs it strict
  in the check verb. `tests/test_stray_audit.py` rides the founding
  cases — the chess-the-rts `bool` and the pykrieg README tail. The
  fleet sweep (all 15 repos): 13 clean; both hits already carry their
  issues (pykrieg #5, chess-the-rts #18 — whose body anticipated this
  very audit). The standards-check.yml wiring (the sparse-checkout
  line + the advisory step) rides a one-commit owner-side follow-up —
  the agent's GitHub App token cannot write workflow files. The flip
  to strict is a later deliberate commit once they report clean.

## 2026-12-23 — the standards story

- #63 the public narrative lands on the mkdocs scaffold, three short
  pages written for the stranger who has never seen the fleet:
  `docs/the-law.md` (fifteen repos, one human, one rules file
  symlinked everywhere — what the law covers and why it is written
  for the bots), `docs/the-gates.md` (the check verb, the five gate
  families, the reusable workflows, branch protection, and the
  compliance model), `docs/the-machinery.md` (deploy-lib, the map
  generators, pr.sh + the private mirror, the toolbox). The
  disclosure law holds: architecture yes, hosts/ids/schedules no.
  Linked from docs/index.md and the README's new-visitor line; the
  docs site grows the trilogy automatically (plain markdown, the
  bank IS the site).

## 2026-12-23 — the merge verb hardens

- #77 the merged branch dies at merge, everywhere: pr.sh deletes the
  remote ref right after the REST merge (tolerant of already-gone)
  and protect.sh flips delete_branch_on_merge=true per repo — the
  header's "delete the branch everywhere" promise is finally true.
  Contract tests ride tests/test_pr_sh.py: a local bare remote whose
  path carries github.com/ (satisfying the remote detection), gh
  stubbed via PATH, and the deletion asserted against the bare.

- #75 the verb waits out the mergeability race before the REST call:
  a bounded poll (§7 — early exit on MERGEABLE, PR_MERGE_BUDGET and
  PR_MERGE_INTERVAL env for the tests, reds warn while protection
  stays the court) — the founding 405 was #70's first merge attempt.
  The stub grew a stateful gh: UNKNOWN n times, then MERGEABLE.

- #82 the create verb composes the whole body BEFORE the create call:
  the opened event's snapshot carries the flow-law Closes link, so the
  gate's snapshot read never races a post-create append (and reruns,
  which replay the stale payload, heal themselves now). The guard
  reads title+body; a readable no-commits error replaces the GraphQL
  shrug; the edit block is gone. Two contract cases: the link rides
  the create call; a citing body gains no second link.

## 2026-12-23 — the GFI door closes

- #76 the good-first-issue requirement is dropped from the tracker
  law: the flagships bullet dies, no repo owes a standing GFI, and
  the label stays reserved for future use. The why: the door-keeping
  duty bred seeded make-work — #69 withheld glossary terms just so
  the issue could exist. The terms land separately; the reservation
  does not survive. Supersedes the flagship clause of the 2026-12-22
  tracker-law row (decisions.md).

## 2026-12-23 — the category taxonomy replaces modes

- #78 modes die; the `class:` line is the two-token category taxonomy —
  maintenance (reserved), shipped, production, infrastructure,
  experimental — plus the optional kind carrying the game bindings
  (LICENSE.ASSETS, the hero capture). The README Status line becomes
  `category · state`; readme_lint reads the kind; the verifier accepts
  both forms — legacy single-token classes warn advisory until the
  fleet sweep lands. standards converts itself in this PR
  (class: infrastructure); the topics mirror on github (#74).

## 2026-12-23 — the glossary catches up

- #69 the three withheld terms land — the court, the sweep, the flip —
  and the glossary sheds what the wave made stale: class reads the
  two-token form, flagship loses its tracker duty, and the lane entry
  (the folders are gone) becomes category. 19 terms, one line each.

- the projects tree flattens: the lane folders are gone, every repo
  sits at the root — protect.sh discovers git repos at `$PROJECTS/*/`
  (no-issue: local-layout housekeeping riding the taxonomy wave).

## 2026-12-24 — the flat-tree landing

- the move landed on the machine: the four lane folders are gone, every
  repo sits at `$PROJECTS/<repo>`; `core.hooksPath` retargeted to
  `../standards/hooks` fleet-wide; the two python venvs rebuilt at the
  new paths.
- the law text catches up: LAYOUT.md, the-law.md, README.md, the
  deploy-lib header, both hook comments, and the docs_map comment read
  the one-up path (`../standards/…`); health.sh walks `$PROJECTS/*/`
  (skipping this repo and `shared/`) and checks the one-up symlink and
  hooksPath.
- the fleet wave follows: one no-issue PR per repo retargets `AGENTS.md`
  to `../standards/AGENTS.md` (pykrieg's `.clinerules` joins the law:
  `AGENTS.md`), and blackjacko/cd50/space-vector source `deploy-lib.sh`
  one level up; the docs_map carriers re-vendor the updated copy.

## 2026-12-24 — the open-issues wave

- #88 the exec bit follows the shebang: `tools/wait-for.sh` and
  `tools/health.sh` become executable — the documented direct
  invocation died on Permission denied, and the pykrieg 0.4.0
  phase-2 session worked around it with `bash …`. The sourced
  `deploy/deploy-lib.sh` loses its pointless bit; `projectmap_py.py`
  and `projectmap_rs.py` normalize to the `python3 tools/<tool>.py`
  convention. `stray_audit.py` pins the law (shebang ⇒ 100755,
  sourced library ⇒ 100644; extensionless hook scripts included —
  git skips a non-executable hook silently);
  `tests/test_stray_audit.py` grows the ExecBit contract and
  `test_wait_for.py` invokes the one-liner directly, so the exec
  bit rides the existing cases. AGENTS.md §2's shell row and
  decisions.md carry the ruling.

- #89 the no-heredocs rule gets its scope: §7 now reads "file edits
  use the editor tools — for one-off edits", keeps the
  preference-drift why, and sanctions the scripted pass for repeated
  similar edits — bulk renames, mechanical migrations — where the
  pattern is fixed and the diff is reviewable. Founding case: the
  pykrieg 0.4.0 clean-break seam, ~250 sites, stalled mid-migration
  on the letter of the rule (owner ruling, decisions.md).

- #90 the comment law goes universal: `tools/comment_lint.py` audits
  every tracked script — any language, any directory (python, gd,
  rust, ts/js, shell; vendored code exempt) — mirroring the canonical
  courts: projectmap_py's strict three-line Python (no keyword
  framing), build_project_map's gd rules, projectmap_mjs's rust rules
  with the wider pub-item set, projectmap.ts's ts regexes, and shell
  gaining the per-function rule, the indented-run rule, and bash -n.
  standards conforms to itself: 23 module headers rewritten to three
  lines, 39 def one-liners added, projectmap.ts/mjs headers fixed,
  the health/pr/protect comment runs compressed. shell_lint leaves
  the check verb (bash -n folded into comment_lint) but stays in the
  tree for the fleet repos still calling it. Advisory in
  standards-check + health.sh per the compliance model; the flip is
  a later deliberate commit. `tests/test_comment_lint.py` pins the
  skins and the parity with projectmap_py and build_project_map.

- #93 the sweep becomes a verb: `tools/sweep.py` walks the tree, runs
  the three wave rules per repo (the two-token class line,
  readme_lint strict, comment_lint), and ensures an open issue exists
  per failing wave — dedupe by title, re-file on regression,
  --dry-run for the look. health.sh's class check upgrades to the
  two-token form (legacy warns citing the sweep). standards informs;
  the repos fix. `tests/test_sweep.py` pins the class rule and the
  filing behavior over a stubbed gh.

## 2026-12-24 — the launch-link rule, the vendor verb, the hardened fetch

- #95 the fleet gitleaks config stops riding an unauthenticated raw
  fetch: the per-IP hourly limit (60/h) met tonight's fleet volume and
  HTML 404/429 pages poisoned the scan (four red jobs in ten minutes).
  secrets-scan.yml now sparse-checkouts standards — authenticated, the
  standards-check shape — validates the TOML ([extend] header) before
  the scan trusts it, and the gitleaks download retries.
- The launch-link rule is scoped by category (the owner's ruling):
  `shipped` games owe a play/store URL in the hero block — Steam, itch,
  wishlist, download, and the play domains all count — while every
  other repo (undeployed games, docs-only, infra) owes the generic one
  action link. `readme_lint.repo_category` reads the two-token class
  line; `action_ok` takes the category. `tests/test_readme_lint.py`
  pins the Steam/itch/undeployed cases end to end.
- `tools/vendor.sh` — the re-vendor verb. Repos carry copies of the
  canonical tools (CI executes them on a lone checkout; symlinks would
  dangle), and the copies drift: tonight's comment-wave findings live
  mostly in stale copies of clean tools. The verb refreshes the copies
  a repo already carries, adds named tools explicitly, --check reports
  drift, --all sweeps the fleet. `tests/test_vendor_sh.py` pins the
  copy, add, and drift behavior.

**2026-12-25** — §7 gains the decision-batching protocol: batched
independent work pins blocking decisions for one review pass (draft
PRs, question-labeled issues, held merges) instead of stalling the
batch on one question. The ask-first law keeps its teeth — the batch's
go covers the work it names; the protocol carries everything it
doesn't. Adopted with the fleet cleanup session as the founding
incident.

**2026-12-25** — the fleet tools go single-source (#105): vendored
copies become symlinks to standards via `link.sh`, CI materializes
`../standards/tools` through the sibling-tools composite action, and
protect.sh/release.sh resolve the repo from the github remote while
protect.sh reads required contexts from each repo's latest successful
main run (#100/#101/#103 ride the same PR). vendor.sh and its test
retire; the "never symlink" doctrine dies with the materialized
sibling.

**2026-12-25** — §3 gains the home-lab rule: CI/CD-shaped work defers
to the runners whenever possible; the dev machine edits, commits,
pushes, and reads the verdict. Full gates go local only when the lab
cannot answer (no runner, secrets-bound steps, or a red needing a fast
local loop); lightweight passes stay local — editing, not CI.

- 2026-12-25 (late) — **the category `production` retires to
  `in-development`** (D1, the archive-review pass): same gloss, none
  of the "finished product" misread. readme_lint, sweep, health.sh,
  the glossary, and the conformance warning follow; the fleet-side
  rename rides cd50 and witchgame, the two repos carrying the old
  token. This PR also lands the count fix (seventeen) and swaps
  LICENSE to the canonical GPL-3.0 text — GitHub classifies it now
  (NOASSERTION dies); the dual-license note stays in the README and
  `licenses/`.

- 2026-12-26 (evening) — **the authorship law** (§10, standards#118):
  every user-facing sentence is human-authored from here on. The em
  dash is the first detected signature: the linters flag it advisory,
  the flow gate bans it in titles and bodies, and all seventeen repos
  carry an authorship issue listing the user-facing files. The issues
  close only on human authorship; the strict flip follows the last
  clear.
- 2026-12-26 (night) — **the authored copy lands** (S10's first clearings):
  the user wrote every user-facing sentence for space-vector and the
  front door; the agent placed it mechanically. space-vector: the
  About/privacy/terms pages, the seven list one-liners, the hub ABOUT
  panel (framed from the same about.html), the six ruled announce
  lines, the ruled game strings, the README. leftcoastgames: the
  profile README (tagline, Start here, the catalog minus the status
  column, socials/email/licenses/credits). Trivial spelling and
  punctuation fixes were logged (leter to later, etc, to etc., the
  Touchdown period, dashes to colons in the short status strings).
  space-vector#51 and leftcoastgames#8 carry the coverage reports and
  close on the v1.2.0 live verification.
- 2026-12-26 (night) — **home-lab goes public** (the safety review's
  sequence, complete): the Brevo relay key rotated, revoked in Brevo,
  and the test mail arrived; the gitea compose publishes the live ssh
  port (51723); the fork PR approval firewall swept to
  all_external_contributors on all seventeen repos by API (the manual
  UI pass died); secret scanning and push protection enabled at
  publication; the visibility flipped. The burned-identifiers rule
  already rode .gitleaks.toml. The history policy stands: rotate it
  stale, the gate catches resurrection.

## 2026-12-28 — the three repos retire

kotoralike, sand-game-with-n-body-gravity, and vector-swarm were
deleted outright (the owner call: the experiments ended, fewer gits
beat archived ones). The health canon map drops the sand-game row;
the sweep rediscovers the fleet at thirteen repos. The runner
retirement rode the media-agent compose; the catalog prune rode the
profile.
- 2026-12-28 — **the wait-once protocol** (#128): the background-wait
  protocol's third law dies; §7 carries the wait-once protocol plus a
  standing repeated-result law. The finding: the old rule backfired —
  a "never" law narrating the polling pattern in every session's
  context (AGENTS.md is fleet-wide by symlink), licensing decorative
  check-ins, and testing call identity while the editor's stop matches
  similarity, so agents polled more and tripped the stop anyway. The
  redesign is mechanical and countable: one wait per job per turn,
  absorbed inside one blocking command (`tools/wait-for.sh`, behavior
  unchanged); the job carries its own follow-ups; a spent budget ends
  the turn with a report after at most one liveness check; and a
  repeated result changes the action, never re-issues a near-copy of
  the last call. The founding-incident story leaves the law (the
  records carry it): the law states the rule, never demonstrates the
  failure.
- 2026-12-28 — **the lane flip** (#131): verdicts move to hosted
  runners and the home lab becomes the on-demand dev-loop gate. The
  founding evidence, both from today: the lab went down and 19 runs
  queued silently across five repos (nothing gates work on a queued
  lab), while chess-the-rts gate slices ground the laptop CPU for an
  hour at a time (exactly the work #108 wanted off the dev machine).
  The new shape: one lane expression fleet-wide — workflow_dispatch
  serves the lab (the repo's own check workflow, dispatched on a
  branch), every gating event runs ubuntu-latest; schedules move
  hosted so godot_watch survives lab death; the c16 deploy runner and
  deliberate compute stay on the lab; #113's security ruling stands
  with a narrower lane. The fallback for a lab-less loop: push and
  let the hosted PR gate answer, or run locally for a fast red.

## 2026-12-28 — kon-kon retires

kon-kon was deleted outright (the owner call: the learning-mode
experiment ends, the project will not return). The health canon map
drops the kon-kon case; the sweep rediscovers the fleet at thirteen
repos. The runner service and env slot rode the media-agent compose,
the catalog prune rode the org profile, and the runbook and roadmap
notes rode home-lab; the gitea mirror and the RTD project die in the
same sweep, and the repo's open issues die with the deletion.

## 2026-12-28 — the lab-check verb lands (#133)

The lane flip got its verb. tools/lab-check.sh checks the repo's
runners first (an offline lab declines before dispatching), dispatches
ci.yml on the named branch, and waits once on the conclusion: one
bounded poll, early exit, the wait-for.sh loop shape. A run still
queued at budget end is cancelled and the §3 fallback prints; a run
already in progress is left alive and named — the budget tells no
pickup from a slow green. The verdict lane stays hosted; the verb
only ever touches the workflow_dispatch lane. tests/test_lab_check.py
drives a stubbed gh through green, red, refusal, no-pickup, and
in-progress paths; docs/instructions.md names the verb next to the
sweep.

## 2026-12-28 — the sweep learns the lane (#134)

The lane flip got its enforcement leg. The sweep gains the lane wave:
it reads each repo's default-branch ci.yml (origin/main, the checkout
as fallback) and fails any runs-on or reusable runner input that puts
self-hosted anywhere but the unified dispatch expression — the legacy
pull_request mapping and bare self-hosted arrays are the drift shapes
it hunts. health.sh carries the same check over the working tree's
default branch, strict, since the fleet main branches are provably
clean today. A repo parked on a feature branch reports its main
truth, not its checkout. tests/test_sweep.py drives the rule through
the conforming shapes (the expression, hosted literals) and the drift
shapes (bare self-hosted, the pull_request mapping, push-conditional
self-hosted), and the filing e2e now covers four waves.

## 2026-12-30 — the wait split and the patch lane (#140)

Two §7 laws moved in one pass, both from the same day's evidence.
The wait-once protocol splits at five minutes: waits judged under
the remembered runtime stay terminal (one in-call wait-for.sh);
waits over it take tools/nudge.sh — one call that returns at once
and leaves an unbounded detached watcher that pings the owner
through ntfy when the sentinel lands, however long that takes (the
chess-the-rts multi-hour e2e epic is the founding case). The
2026-12-28 spent-budget rule made the human the timer; the watcher
makes the ping the timer, and the check's observed runtime now
lives in docs/instructions.md next to the check verb so budgets
come from memory, not guesses. The self-contained lane went
patch-first: clone, all work in the clone, local commits, nothing
asked mid-turn, the patch delivered to
.zai/<repo>-<issue>-<slug>.patch (.zai/ entered the universal root
and the universal gitignore), and branch, push, and PR deferred to
the explicit go — the stavka z.ai run was the founding shape. The
editor extension cannot self-wake (scheduling is CLI/SDK/Kanban-
only; hooks SDK-only), so the ntfy ping is the wake mechanism; the
topic rides shared/.env and is never echoed.
tests/test_nudge.py drives the contract against a local ntfy
stand-in: the decline, the landed no-op, the one-ping landing, the
unbounded wait, the detached registration, the dedupe.


## 2026-12-30 — the lab lane carries the full gate (#142)

The §3 lab clause sharpened by one sentence of owner ruling: the
lab's on-demand run is the FULL check verb — a repo's dispatch lane
executes the complete gate (the build, the headless batteries, the
smokes), never a partial mirror — and local compute serves exactly
two lanes: the short in-development checks (editing, not CI) and
the fallback when the lab is offline; the full gate never grinds
the laptop while a runner waits. The founding drift is the
chess-the-rts close-out: its ci.yml header kept the gameplay
smokes "local via check.sh" while its ~3 h gate (D55) faced an
online idle runner and a self-hosted lane that had never yet
executed. The hosted-verdicts sentence and the untrusted-refs
bullet stand unchanged; repos whose dispatch lanes mirror `check`
partially owe amendments — chess-the-rts carries the first on its
close-out branch.


