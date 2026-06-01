---
name: migration
description: "Manual workflow: plan and implement DB/API/data migrations safely."
---

# /migration

Use when the user explicitly invokes `/migration <goal>`.

Workflow:
1. Analyze current schema/contracts/data flow.
2. Plan forward and rollback path.
3. Keep migration backward-compatible when possible.
4. Add tests/validation.
5. Update docs/context.
6. Flag irreversible steps.
