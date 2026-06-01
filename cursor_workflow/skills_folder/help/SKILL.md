---
name: help
description: "List the available workflow commands grouped by purpose, with a one-line description of each."
---

# /help

Use when the user explicitly invokes `/help`. Print the command list below (adjust if
skills were added/removed locally). Keep it concise — this is a map, not a manual.

```md
## Workflow commands

### Project setup
- /start <description>   — bootstrap an empty project + .project-context
- /build                 — analyze an existing repo, build project context

### Pipeline 1 — Development
- /develop <task>        — full pipeline: clarify → analyze → plan → implement → tests → [security] → verify → review → context
- /debug <problem>       — find root cause, minimal fix, regression test
- /refactor <target>     — structural change, no behavior change
- /test                  — run the narrowest useful checks, honest statuses
- /pr-review             — review changes against git diff
- /review-code [file]    — review a file/piece of code locally, no git
- /security-review       — security review + secret_scan & dependency_audit

### Pipeline 2 — PR / Merge
- /pr                    — pre-flight, PR description, commit message, update memory
- /release               — SemVer bump, changelog, rollback plan
- /ci-cd <goal>          — create/update CI/CD incl. security jobs

### Research & specialized
- /browse <topic>        — research the web for current best/practical approaches; summary can feed /develop
- /docs                  — update README/docs/API docs
- /migration             — DB/API/data migration plan + implementation
- /performance           — profiling / performance improvements
- /dependency-update     — safe dependency updates
- /api-contract          — API contracts / schemas / backward compatibility
- /commit-message        — suggest a human commit message

### Meta
- /help                  — this list

Two pipelines, never mixed: `/develop` ends with working, reviewed, verified code;
`/pr` produces the merge artifacts. See DEFINITION_OF_DONE.md for what "done" means.
```
