# the-law.md — one file, every repo

The problem this system solves is boring and universal: fifteen
repositories, one maintainer, and every repo solving the same problems
a different way — different CI shapes, different README structures,
different commenting conventions, secrets drifting toward the commits.
A solo developer's fleet drifts unless something holds it still.

## The answer: one rules file, symlinked everywhere

`AGENTS.md` is the single source of truth for how every repository in
the fleet behaves. Each repo carries two symlinks:

```
.clinerules -> AGENTS.md
AGENTS.md   -> ../../standards/AGENTS.md
```

Edit the law once, in the `standards` repo, and every repo's working
copy updates — there is no per-repo copy to forget.

The law is deliberately short and covers only what must be uniform:

- **Boot order** — what an agent (or a new contributor) reads first:
  the repo's own instructions, then the issue tracker, then the
  generated map of the code, then the development log.
- **The comment law** — one documentation shape, five language
  "skins" (GDScript, TypeScript, Rust, Python, shell). A machine can
  audit it; a reader can rely on it.
- **The gate** — one `check` verb per repo, and nothing is done until
  it is green (see [the gates](the-gates.md)).
- **The deploy ritual** — the same six steps every time: check green,
  build, announce, ship, verify, purge (see [the machinery](the-machinery.md)).
- **The secret law and the disclosure law** — no credentials in any
  repo, ever; public repos publish behavior, not runbooks.
- **The memory duty** — the repo's `docs/` directory is the bank:
  rulings, state, activity, and history each have exactly one home.

## Law, bank, and machinery

The `standards` repo keeps three kinds of content, and only there:

| Kind | Where | Examples |
|:---|:---|:---|
| The law | root | `AGENTS.md`, `LAYOUT.md` |
| The bank | `docs/` | [decisions.md](decisions.md), [dev_log.md](dev_log.md), [instructions.md](instructions.md) |
| The machinery | `tools/`, `.github/workflows/` | the auditors, the PR verb, the reusable CI |

A ruling is a dated row in `decisions.md` with the *why* recorded
next to the *what*. When the why stops being true, the ruling is
superseded in writing — never silently.

## Why write law for bots?

The fleet is maintained with agent assistance — the law's first
audience is a machine reading it at the start of a session. That
constraint is a feature: text a bot must obey tends to be short,
imperative, and unambiguous, which is exactly the text a human
stranger can also follow on the first read.
