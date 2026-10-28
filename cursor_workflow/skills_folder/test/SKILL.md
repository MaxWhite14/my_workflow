---
name: test
description: "Run relevant checks for a requested area or current task diff, with honest evidence and no unsolicited fixes."
---

# test

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Inspect the requested scope/current task diff, real manifests and existing evidence.
2. Map affected behavior to tests. Apply shared verification rules: targeted first, broaden for risk; build when compiled/packaged behavior is affected.
3. Record exact command, cwd, relevant input state, environment assumptions and result. Reused evidence must be explicitly identified.
4. Diagnose failures; change code only when fixing is authorized. Label pre-existing failures only with evidence.
5. Report results and uncovered criteria briefly; missing tools/checks are not passes.
