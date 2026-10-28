---
name: swarm
description: "Run a task explicitly as head plus worker swarm with a visible decomposition, per-worker verdicts and head-side integration."
---

# swarm

Read `.agent-workflow/WORKFLOW.md` and `.agent-workflow/SWARM.md` if not already
loaded. Swarm orchestration is the default mode anyway; this skill makes the
decomposition visible and is the entry point when the user asks for it.

## Procedure
1. Define the goal and acceptance criteria. Decompose into slices that each fit one brief, a bounded file set and a done-when check; list the dependency order. Show the slice list briefly to the user; do not wait for approval unless a material decision is open.
2. Send scouts for unknown territory first and record their facts in the task file so later briefs do not rediscover them.
3. Brief builders and checkers per SWARM.md; independent briefs go out together, dependent ones after their inputs exist. Parallel builders never share a file.
4. Evaluate each result: scope, diff versus report, evidence, stop conditions. Record the verdict in the task file. Redo with the named defect; after two failed rounds re-split or do the slice in the head.
5. Integrate accepted results in dependency order, run affected checks on the integrated state, and have a checker review the integrated diff for non-trivial changes. Fix and rerun.
6. Evaluate Definition of Done and report result, evidence and gaps concisely. Delegation logs stay in the task file. Without a host delegation mechanism, execute the same slices sequentially and say so.
