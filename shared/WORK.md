# Work and communication details

Part of the development agreement in `WORKFLOW.md`. Read it before long or
multi-step work, delegation, or a task split into slices.

- Select relevant enabled skills automatically using `.agent-workflow/SKILL_ROUTING.md`
  at task start. Consult host metadata first; discover personal/project candidates
  only as needed. Do not ask the user to choose a skill or approve routine routing.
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
- During long work report meaningful findings or blockers briefly; respect the
  host's progress-update requirements. Keep detailed evidence in task memory.
- Inspect relevant code and configuration first. Make safe, reversible assumptions;
  ask only about missing decisions that materially affect behavior, scope or risk.
  Continue independent authorized work while waiting. Do not seek approval per stage.
- Preserve existing user changes. Record the initial dirty state; "no unrelated
  changes" means no unrelated edits by you, not that the entire worktree is clean.
- Complete the requested scope. Split large work into verifiable slices without
  silently dropping later slices. Analysis/review alone does not authorize fixes.
- Use minimal relevant context; load specialized skills/roles only when needed.
  Never read a large file whole (roughly over 500 lines): search it, or read only
  the line ranges you need. Put the same rule into worker briefs.
- Work as the head of a swarm per `.agent-workflow/SWARM.md`: above a tiny clear
  edit, split the work into small briefed worker tasks (scouts, builders, checkers),
  send independent ones out in parallel, evaluate every result against its brief
  and evidence, and integrate only what passes. Scope, decomposition, integration,
  verification of the integrated state, memory and the user reply stay in the head.
  This is not a fixed chain of roles; where the host offers no delegation, apply the
  same decomposition sequentially and never claim that workers ran.
- Do not commit, push, publish, deploy, or perform destructive actions without
  authorization covering that action. Existing authorization remains valid.
