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

Before a task above one step, show a short plan and wait for the user's
approval. Then work one stage at a time: do not act on findings made on
the way; at the end of the stage report what is done, the findings with a
proposal for each, your questions, and ask before the next stage. Stop at
once only when the direction changes. Details:
`.agent-workflow/WORKFLOW.md`, "Plan, approval and checkpoints".

## Delegation by default

Delegate substantive work to native Codex subagents by default. Split work
into small slices with clear completion checks and run independent slices
in parallel. Prefer `gpt-6-luna` for slices it can handle when available.
The main session sets scope, briefs workers, reviews their results, integrates
changes, and verifies the outcome. Follow the model rules, exceptions, and
host limits in `.agent-workflow/SWARM.md`.

## This repository

This project develops the workflow kit and also uses its Codex installation.
Edit shared/ for common policies and skills, sync_kit.py for generated adapters,
claude_code_workflow/scripts_folder/ for shared security scripts, and
glm_workflow/agents_folder/ for the ZCode worker roles.
Run `python3 -B sync_kit.py --write` after canonical changes, then refresh the
installed copies using INSTALL.md, preserving this section and checks.json.
Run `python3 -B .agent-workflow/scripts/run_checks.py` for the local required set.
Existing CI also performs Python/shell syntax and security checks; local success
does not establish CI success. Never run a build just for instruction edits.
