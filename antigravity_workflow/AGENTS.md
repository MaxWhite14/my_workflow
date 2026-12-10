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

## Delegation in Antigravity CLI

This section is for Antigravity CLI sessions; other tools follow their own adapter.
Subagents are `.agents/agents/<name>/agent.md`, called with `invoke_subagent`; calls made in
one turn run in parallel. Delegate substantive work by default: the head cuts
the approved stage into atoms with disjoint files and hands one to each worker.
The head keeps scope, integration, final verification and the reply.
Two model tiers are fixed by this kit: the coordinator runs on `pro` (Neon/Carbon),
scout, developer and checker run on `flash` (Hydrogen). Each role names its
own `model:` tier in its frontmatter, so the choice survives a change of the session
model. Their contract is `.agent-workflow/SWARM.md`.
