# glossary.md — the fleet's shorthand

One line per term, alphabetical. Each entry points at the home that
carries the full law — the glossary indexes, it does not restate.

- **atom** — an issue-sized unit of work; issues are the dev flow's atoms (AGENTS.md §7).
- **the bank** — `docs/`, the fleet's memory (AGENTS.md §6).
- **canonical set** — the bank's five fixed files: instructions, dev_log, decisions, ROADMAP, PROJECT_MAP (AGENTS.md §6).
- **check verb** — the one command that runs the gate — `npm run check` / `./tools/check.sh` / `make check` (AGENTS.md §3).
- **class** — a repo's shape driver — game, library, docs-only, infra — read by the conformance check (LAYOUT.md).
- **flagship** — a strongest-evidence repo; the five that keep good-first-issue doors open (AGENTS.md §6).
- **flow gate** — the PR-shape check: conventional title, kebab-case branch, issue linkage (AGENTS.md §7).
- **gate** — a check family proved by the `check` verb and CI — the only court (AGENTS.md §3).
- **lane** — a repo's place in the projects tree: active, inactive, speculative, experimental (AGENTS.md §0).
- **the law** — `AGENTS.md`, the one rules file every repo symlinks (this repo, root).
- **manifest** — the `gates:` line in `docs/instructions.md`: five families, each `on` or `stub(#N)` (AGENTS.md §3).
- **the one PR verb** — `standards/tools/pr.sh`: start, create, status, merge — the only door into `main`.
- **pull mirror** — the gitea remotes: pull-only, synced on merge via the mirror-sync API (decisions.md, 2026-12-19).
- **ruling** — a dated decision with the why, in `docs/decisions.md` (AGENTS.md §6).
- **stub** — a gate family declared `stub(#N)`, passing trivially while citing its open hand-roll issue (AGENTS.md §3).
- **wave** — a named batch of related work riding one branch; the label marks it in flight (AGENTS.md §6).
