# ZCode agents

Source of the worker roles. Copy `*.md` from this folder (not this README) into
`.zcode/agents/` of the target project. ZCode loads that folder when a session
starts or is resumed; a session that is already running may keep the roles it
loaded, so start a new session after adding or changing a role.

Every file carries the worker contract from `.agent-workflow/SWARM.md`: a worker,
not the owner; one brief; report scope conflicts and stop conditions instead of
changing scope; no commit, push, install or destructive actions; evidence as exact
command, cwd and result or `path:line`.

## Default workers

| Agent | Kind | Tools | Use |
|---|---|---|---|
| `scout` | scout: facts with `path:line` | read-only + search | locate code, callers, configs, tests, docs |
| `developer` | builder: one slice in a named file set, diff summary + check | edit within scope + run | implement one slice with its tests |
| `checker` | checker: one check or diff review, evidence or findings | read-only + run | run a named check, review a diff |

## Optional specialists

Prefer the defaults; a specialist adds its own procedure.

| Agent | Kind | Notes |
|---|---|---|
| `architect` | scout | read-only; constraints, risks and verifiable slices before code edits |
| `pr-writer` | scout | read-only; only when the user asks for a PR description or commit message |
| `reviewer` | checker | read-only; diffs of base...HEAD, working tree and untracked files |
| `security-reviewer` | checker | read-only; runs the security scripts in `.zcode/scripts/`, reports findings |
| `test-engineer` | builder | adds or updates tests in the files the brief names, runs targeted checks |
| `devops` | builder | CI/CD, Docker, deployment and environment config; never deploys or stores secrets |
| `performance-engineer` | builder | measures before and after; behavior unchanged |
| `release-manager` | builder | changelog, version and checklist files; never tags, publishes or deploys |
| `context-maintainer` | builder | edits only the `.project-context/` files the head names; the head owns task memory |

## Frontmatter ZCode reads

The frontmatter is flat: single-line `key: value` entries and `- item` lists.
`name` and `description` are required. Every role here also sets
`injectAgentsMd: false` and lists `tools` without `Agent`, so a worker gets no
project instructions beyond its brief and cannot start workers of its own. There
is no `Grep`, `Glob` or `MultiEdit` tool in ZCode: the roles search with `rg`
through `Bash`.

The roles ship without a `model:` line and inherit the session model. To run the
workers on a smaller model than the head, add two lines to each installed role:
`model: <provider>/<model-id>` with the value the ZCode model picker shows, and
`thoughtLevel: <level>` with one of the levels the picker offers for that model.
A pinned model without a thought level does not start. The kit's validator rejects
both keys in this folder: they depend on the account.
