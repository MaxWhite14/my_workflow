# Memory details

Part of the development agreement in `WORKFLOW.md`. Read it before writing
durable facts, archiving tasks or preparing a handoff.

- At task start read `.project-context/working-context.md`, the relevant
  `.project-context/local/tasks/<task-id>.md`, and only needed reference files.
  Task ids are `<YYYY-MM-DD>-<slug>`; start a new task file from
  `.agent-workflow/templates/task.md`. One-turn and read-only questions need none.
  Verify memory against current code/config; record discrepancies that matter.
- Store durable shared facts in version-controlled `.project-context/`:
  working-context.md (short index/current architecture), commands.md,
  test-strategy.md, known-risks.md and decisions/ as needed.
- Store local task state/evidence in ignored `.project-context/local/`.
  Use one task file per task to avoid parallel work overwriting a global scratchpad.
  Include goal/criteria, decisions, completed work, delegations with their
  verdicts, checks with provenance, unsuccessful approaches, blockers and the
  exact next step. Keep it concise.
- Checkpoint after meaningful implementation/check/review milestones, before a
  planned pause or handoff, and when blocked. This applies to debug, refactor,
  migrations and ordinary requests, not only develop/task-loop. Abrupt termination
  may lose work since the last checkpoint; never promise automatic total recall.
- On resume reconcile branch, working tree and evidence before continuing. Do
  not repeat completed work or answered questions solely because chat was reset.
- Update durable facts only when they change; deduplicate existing notes. Record
  task status with the set in `DEFINITION_OF_DONE.md`; keep implemented, verified
  and shipped as distinct facts. PR preparation is not
  shipment. Do not duplicate a changelog entry in develop and pr.
- Archive completed local tasks when needed; keep the working index short.
  Never store secrets, raw logs, full diffs or conversation transcripts.
- For analysis-only tasks, update local notes only when useful for continuation;
  avoid manufacturing project changes. When no memory fact changed, no write needed.
- Local notes do not travel to a new clone. For cross-machine handoff, explicitly
  prepare a sanitized shared handoff when requested; do not publish local notes
  or unignore legacy memory wholesale.
