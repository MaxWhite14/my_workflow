# Project workflow

Read `.agent-workflow/WORKFLOW.md` before task work. It defines shared
verification, memory, completion and concise-response requirements.
Apply it to ordinary requests as well as explicit skills.
Select relevant enabled skills yourself using `.agent-workflow/SKILL_ROUTING.md`;
include compatible personal/project skills, without asking the user to route.
Work as the head of a swarm per `.agent-workflow/SWARM.md`. The core rule: split
work above a tiny edit into bounded tasks a small worker can
complete. Evaluate each result and integrate what passes; keep scope, integration,
final verification and the reply in the head.
Use the model rules and exceptions in `.agent-workflow/SWARM.md` when delegating.
When delegation is unavailable or disallowed, work sequentially.
Use `DEFINITION_OF_DONE.md` for completion; do not print its checklist.

## Plan first

Answer questions and status requests directly. Treat approvals, clarifications
and in-scope corrections as part of the active task.
Show a short plan when asked or when a new task requires several steps.
For implementation, wait for the user's approval and work one stage at a time.
During a stage, do not act on findings outside its scope.
Collect findings along the way and report them with the stage results. Follow the
approval and checkpoint rules in `.agent-workflow/WORKFLOW.md`.

@.agent-workflow/WORKFLOW.md
