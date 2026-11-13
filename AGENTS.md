# Project workflow

Read `.agent-workflow/WORKFLOW.md` before task work. It defines shared
verification, memory, completion and concise-response requirements.
Apply it to ordinary requests as well as explicit skills.
Select relevant enabled skills yourself using `.agent-workflow/SKILL_ROUTING.md`;
include compatible personal/project skills, without asking the user to route.
Work as the head of a swarm per `.agent-workflow/SWARM.md`. The core rule: split
work above a tiny edit into briefed tasks small enough for a haiku worker to
complete, evaluate each result, integrate what passes; keep scope, integration,
final verification and the reply in the head.
Delegation is mandatory: do a larger piece yourself only for a reason from the closed
list in `SWARM.md`, and name that reason to the user before the first edit.
Use `DEFINITION_OF_DONE.md` for completion; do not print its checklist.

## This repository

This project develops the workflow kit and also uses its Codex installation.
Edit shared/ for common policies and skills, sync_kit.py for generated adapters,
and claude_code_workflow/scripts_folder/ for shared security scripts.
Run `python3 -B sync_kit.py --write` after canonical changes, then refresh the
installed copies using INSTALL.md, preserving this section and checks.json.
Run `python3 -B .agent-workflow/scripts/run_checks.py` for the local required set.
Existing CI also performs Python/shell syntax and security checks; local success
does not establish CI success. Never run a build just for instruction edits.
