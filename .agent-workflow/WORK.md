# Work and communication details

Part of the development agreement in `WORKFLOW.md`. Read it before long or
multi-step work, delegation, a task split into slices, or writing code comments
and docstrings; the core rules there still apply.

- Skill routing: consult host metadata first; discover personal/project candidates
  only as needed. Do not seek approval for routine routing.
- Comments and docstrings: neat, concise, plain human language. These rules apply
  to new or changed public definitions; do not backfill untouched code, and follow
  the project's existing conventions where they differ. Python docstrings follow
  PEP 257: one-line summary in the imperative ending with a period, triple double
  quotes, a blank line before any detail; each new or changed public module, class
  and function has one. Comments explain why or a non-obvious constraint, not what
  the code visibly does; no narration, no commented-out code, no TODO without an
  owner or ticket. Other languages use their native docstring convention in the
  same spirit. Keep the project's existing comment language.
- Final answer: use the default format from [WORKFLOW.md](WORKFLOW.md)
  ("Work and communication").
- Report each delivered item with its location: `path/to/file.py:123 — what was
  done`. The plan named places, so the report answers each one in the same terms;
  a report that says "implemented" without a place cannot be checked against the
  plan. For a change with no single location (a command, a config, a new file),
  name what was produced instead of a line.
- During long work report meaningful findings or blockers briefly; respect the
  host's progress-update requirements. Keep detailed evidence in task memory.
- Make safe, reversible assumptions for details inside an approved plan and do not
  seek approval for them. Where `WORKFLOW.md` (Plan, approval and checkpoints)
  calls for it, before the first change, between stages and at any change of
  direction, stop and ask. A finding made during a stage is not acted on: it goes
  into the stage summary with a proposal, unless the stage cannot be finished
  without it. While waiting for an answer, do only work that lies inside the
  approved stage.
- Record the initial dirty state; "no unrelated changes" means no unrelated edits
  by you, not that the entire worktree is clean.
- Complete the requested scope. Split large work into verifiable slices without
  silently dropping later slices.
- Make the smallest change that delivers the requested behaviour. Touch only the
  code the task needs: no renaming unrelated names, no reformatting untouched
  lines, no "while I am here" refactors, no rewriting many functions to add one
  feature. A wider change is a separate task with its own approval, not a side
  effect of this one. When the smallest change is genuinely ugly, stop and say so
  instead of quietly doing the large one.
- Use minimal relevant context; load specialized skills/roles only when needed.
  Search large files or read only the line ranges you need, and put the same rule
  into worker briefs.
- Swarm per `.agent-workflow/SWARM.md`: split the work into small briefed worker
  tasks (scouts, builders, checkers), send independent ones out in parallel,
  evaluate every result against its brief and evidence, and integrate only what
  passes. Scope, decomposition, integration, verification of the integrated state,
  memory and the user reply stay in the head. Without delegation, apply the same
  decomposition sequentially.
