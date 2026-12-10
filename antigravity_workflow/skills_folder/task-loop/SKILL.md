---
name: task-loop
description: "Implements a large task in resumable, independently checked slices with persisted state; also resume and read-only status. Use when work spans sessions or more than ~5 slices; for normal changes use develop."
---

# task-loop

Applies: `.agent-workflow/WORKFLOW.md` (verification, memory, concise output).
Delegate only under the rules in `.agent-workflow/SWARM.md`. Otherwise run slices
sequentially and record their evidence directly.

## Procedure
1. Persist goal, acceptance criteria, decisions and ordered subtasks in .project-context/local/tasks/<id>.md. Each subtask has dependencies, done-when checks and its own subtask status (pending/in-progress/done/blocked); the task Status uses the DEFINITION_OF_DONE.md set.
2. Show the plan (goal, criteria, ordered subtasks) and wait for the user's approval before the first change, as `.agent-workflow/WORKFLOW.md` (Plan, approval and checkpoints) requires. Inside the approved plan ask only unresolved material questions.
3. For each actionable subtask: mark in-progress, brief a worker (or a few independent ones), evaluate and integrate per `.agent-workflow/SWARM.md` (Evaluate, Integrate), check its criteria on the integrated state, record evidence and the delegation verdict, and mark done only when verified by the head. Independent subtasks run in parallel.
4. A discovery made during a stage is not acted on: it goes into the stage summary with a proposal; one that changes the direction or prevents finishing the stage stops the work for a question first. Continue independent subtasks that stay inside the approved plan when one is blocked.
5. Repeated failure requires a new evidence-based hypothesis or a revised plan; stop and report when no safe useful next step remains. Do not blindly retry or abandon solely after a fixed attempt count.
6. At closure, every required subtask must be done AND the whole goal must have passing integration evidence for the final inputs. Reuse valid checks; run missing integration checks.
7. Review the full task diff. After fixes, recheck affected behavior. Any blocked/in-progress/pending subtask or unmet mandatory criterion prevents Status: done.
On resume reconcile task state with current code, user changes and evidence; continue at the next actionable step. If multiple unfinished tasks fit, ask which.
Status requests only read and summarize state; they do not edit files or resume execution.
