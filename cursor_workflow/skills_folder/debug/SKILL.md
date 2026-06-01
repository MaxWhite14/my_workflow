---
name: debug
description: "Manual workflow: diagnose a bug or failing command using evidence-first debugging."
---

# /debug

Use when the user explicitly invokes `/debug <problem>`.

Workflow:
1. Reproduce or inspect the error.
2. Gather logs/output minimally.
3. Identify likely root cause.
4. Propose fix plan.
5. Apply minimal fix only if requested or clearly in scope.
6. Add regression test when feasible.
7. Report commands run.

Do not guess root cause without evidence.
