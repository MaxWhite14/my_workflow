---
name: build
description: "Manual workflow: analyze the repository and build or refresh local .project-context."
---

# /build

Use when the user explicitly invokes `/build`.

Goal: analyze existing repo and create/update `.project-context/`.

Do:
1. Inspect README, manifests, lockfiles, configs, tests, docs, source tree.
2. Inspect `.cursor_workflow/rules/agents/`.
3. Detect stack, commands, architecture, conventions, risks.
4. Create/update context files including `agent-library.md` and `agent-routing.md`.
5. Do not modify product code.
6. Do not commit.

Final output:

```md
## /build completed
### Detected stack
### Context files created/updated
### Commands detected
### Risks / unknowns
### Recommended next step
```
