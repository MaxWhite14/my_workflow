---
name: loop
description: "Implement a large task in resumable, independently checked slices; also supports resume and read-only status."
---

# loop

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Persist goal, acceptance criteria, decisions and ordered subtasks in .project-context/local/tasks/<id>.md. Each subtask has dependencies, done-when checks and pending/in-progress/done/blocked status.
2. Ask only unresolved material questions; when none exist, continue without a plan approval round. Show a short plan for substantial work.
3. For each actionable subtask: mark in-progress, brief a worker (or a few independent ones) per `.agent-workflow/SWARM.md`, evaluate the result against the brief, integrate it, check its criteria on the integrated state, review relevant risk, record evidence and the delegation verdict, and mark done only when verified by the head. Independent subtasks run in parallel; the head never edits two workers' files behind their backs.
4. Update the plan before acting on discoveries. Continue independent authorized subtasks when one is blocked.
5. Repeated failure requires a new evidence-based hypothesis or a revised plan; stop and report when no safe useful next step remains. Do not blindly retry or abandon solely after a fixed attempt count.
6. At closure, every required subtask must be done AND the whole goal must have passing integration evidence for the final inputs. Reuse valid checks; run missing integration checks.
7. Review the full task diff. After fixes, recheck affected behavior. Any blocked/in-progress/pending subtask or unmet mandatory criterion prevents Status: done.
On resume reconcile task state with current code, user changes and evidence; continue at the next actionable step. If multiple unfinished tasks fit, ask which.
Status requests only read and summarize state; they do not edit files or resume execution.
