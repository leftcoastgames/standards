<!-- One concern per PR. The gate must be green before merge (AGENTS.md §9).
     The flow gate enforces the shape: conventional title, kebab-case branch,
     and a linked issue unless the PR carries the `no-issue` label. -->

## What & why

<!-- The change, the reason, and the ruling or issue it lands. -->

## Gate

- [ ] local `check` green
- [ ] CI green
- [ ] conventional commit(s) — `type(scope): subject`
- [ ] issue linked below (`Closes #N`) — or the `no-issue` label

Linked issue: #N