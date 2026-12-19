# Roadmap

The dev flow (AGENTS.md §7) is a one-way street: brainstorm docs
(unstandardized) → this file (the standardized map) → feature issues →
a feature branch (`pr.sh start <issue>`) → PR (the flow gate) → main.
Issues are the atoms; this file is the map.

## Now

- [x] the enforced dev flow: the roadmap law, the flow gate, pr.sh start (#20)
- [x] wave 2: migrate the fleet — ROADMAP, issues, the current_plan stub (#21)
- [ ] triage the open dependabot PRs (#22)

## Next

- [x] the universal gate set — a11y, credits, map lint, tests everywhere (#5)
- [ ] decide the space-vector release.yml shape (#23)
- [ ] diagnose the pykrieg pull_request trigger (#24)
- [ ] verify the deploy.local.example.json copies against the canonical schema (#28)

## Later

- the godot-version watcher (#6) — dependabot has no godot manager; roll our own
- swap the pr.sh merge gitea sync for a gitea push mirror (#26)
- full gitea-actions independence (#27) — the syntax is portable; only if github-the-court ever needs to go
- streamslop's 91MB wardrobe GLB — LFS/optimization candidate (tracked in streamslop's own roadmap)
