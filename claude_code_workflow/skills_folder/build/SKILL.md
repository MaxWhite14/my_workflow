---
name: build
description: "Analyze an existing repository and create or refresh project context; this skill does not compile the app."
---

# build

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Read actual manifests, entry points, test layout, configs and CI; use installed detect_stack.py if useful.
2. Derive architecture, commands, conventions, testing strategy and risks with source references. Distinguish detected facts from proposals.
3. Merge durable facts into .project-context/working-context.md, commands.md, test-strategy.md and other needed documents. Preserve manual notes; do not create empty files.
4. Mark commands read from configuration as detected, not executed. Record missing project quality checks.
5. Apply the shared memory policy. Do not install dependencies, compile or modify product code merely to collect context.
