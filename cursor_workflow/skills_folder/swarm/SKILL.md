---
name: swarm
description: "Runs a task as head plus workers with the decomposition and per-worker verdicts shown to the user. Use when the user asks to see the decomposition, and only then; otherwise use develop or task-loop."
---

# swarm

Applies: `.agent-workflow/WORKFLOW.md` (verification, memory, concise output) and `.agent-workflow/SWARM.md`.

## Procedure
1. Follow `.agent-workflow/SWARM.md` for decomposition, briefs, evaluation and integration; do not wait for approval unless a material decision is open.
2. Show the user the slice list with dependency order, a one-line summary of each worker brief, and each worker's verdict (accept, accept with head fixes, redo or reject; re-split or done in the head when noted).
3. Report the result, evidence and gaps concisely. Without a host delegation mechanism, run the same slices sequentially and say so.
