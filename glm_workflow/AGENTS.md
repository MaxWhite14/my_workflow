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

## Delegation in ZCode

This section is for ZCode sessions; other tools follow their own adapter.
Delegate substantive work to subagents by default. Split work into small
slices with clear completion checks and run independent slices in parallel.
The main session sets scope, briefs workers, reviews their results, integrates
changes, and verifies the outcome.
The head is the brain and the workers are the hands: the head makes every
decision (what to change, in which files, with which commands, and what a
correct result looks like) and each worker executes one piece. Cut and write
every worker task for the small model: exact paths, the exact change, the exact
commands to run, the expected shape of the result and a done-when check.
The worker roles (`scout`, `developer`, `checker` and the specialists) live in
`.zcode/agents/`; their contract is `.agent-workflow/SWARM.md`. Follow the
model rules, exceptions and host limits there.
