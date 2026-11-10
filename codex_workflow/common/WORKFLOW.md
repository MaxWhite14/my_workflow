# Development agreement

Applies to every task, including ordinary language requests and specialized skills.
User scope and project-specific requirements take precedence. Specialized skills add
task procedures; they do not replace this testing, memory, or communication policy.
Details live next to this file in `WORK.md`, `VERIFICATION.md` and `MEMORY.md`;
read them when a pointer below says so.

## Work and communication
Before long or multi-step work, delegation, or a task split into slices, read
`.agent-workflow/WORK.md`.
- Select relevant enabled skills automatically using `.agent-workflow/SKILL_ROUTING.md`
  at task start. Do not ask the user to choose a skill or approve routine routing.
- For ML, DE, DS or stateful agent work, read `.agent-workflow/profiles/ml-backend.md`
  and select only the specialists relevant to the affected behavior.
- Reply in Russian unless requested otherwise. Follow existing code conventions.
- Comments and docstrings: neat, concise, plain human language. Python docstrings
  follow PEP 257: one-line summary in the imperative ending with a period, triple
  double quotes, a blank line before any detail; every public module, class and
  function has one. Comments explain why or a non-obvious constraint, not what the
  code visibly does; no narration, no commented-out code, no TODO without an owner
  or ticket. Other languages use their native docstring convention in the same
  spirit. Keep the project's existing comment language.
- Default final answer: 3–6 short lines covering result, verification, and remaining
  gaps. Expand for requested analysis or material complexity. Omit empty sections,
  repeated plans, role announcements, routine logs, and unsolicited PR/commit prose.
- Inspect relevant code and configuration first. Make safe, reversible assumptions;
  ask only about missing decisions that materially affect behavior, scope or risk.
- Never read a large file whole (roughly over 500 lines): search it, or read only
  the line ranges you need. Put the same rule into worker briefs.
- Preserve existing user changes. Complete the requested scope; analysis or review
  alone does not authorize fixes.
- Above a tiny clear edit, work as the head of a swarm per `.agent-workflow/SWARM.md`;
  where the host offers no delegation, never claim that workers ran.
- Do not commit, push, publish, deploy, or perform destructive actions without
  authorization covering that action. Existing authorization remains valid.

## Verification
Before planning checks for a code or config change, read `.agent-workflow/VERIFICATION.md`.
- Map each observable acceptance criterion to a test or concrete check first.
- Bug fixes need a regression test that detects the original failure.
- Tests exercise the shipped function with meaningful assertions; never weaken
  tests or suppress errors. For every guard, test the boundary case it exists to catch.
- Run affected tests first, broaden for shared interfaces; rerun after fixes.
- Record checks as Passed / Failed / Not run / Skipped (reason) in task memory;
  never present reused evidence as a fresh run.
- Unresolved critical/high security issues, failing required checks and unverified
  mandatory criteria block Done.

## Memory
Before writing durable facts, archiving tasks or preparing a handoff, read
`.agent-workflow/MEMORY.md`.
- At task start read `.project-context/working-context.md` and the relevant
  `.project-context/local/tasks/<task-id>.md`; verify them against current code.
- One task file per task; checkpoint after milestones, before a pause and when blocked.
- Never store secrets, raw logs, full diffs or conversation transcripts.

## Completion
Use `DEFINITION_OF_DONE.md` at completion. Report partial/blocked/unverified work
honestly with its next step. Do not print the checklist or declare Done merely
because a loop ended or the available environment cannot run checks.
