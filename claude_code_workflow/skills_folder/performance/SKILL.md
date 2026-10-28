---
name: performance
description: "Investigate or improve a specific performance problem using reproducible measurements."
---

# performance

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Establish the workload, environment and metric; measure or obtain a trustworthy baseline.
2. Profile the relevant path and form a bottleneck hypothesis. Do not optimize unrelated code.
3. When changes are authorized, implement a focused improvement and compare on equivalent inputs/environment.
4. Preserve behavior with appropriate tests; report regressions and measurement uncertainty.
5. Record the baseline, result and reproduction command concisely; no unsupported speedup claims.
