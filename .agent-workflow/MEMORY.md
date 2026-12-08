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

## Rule revision
A rule is a cost paid on every session, so it needs a reason to exist and a way
to leave. No periodic review: reviews without a trigger do not happen. Instead,
run this check at the moment it matters — before adding a rule, before removing
one, and when a rule is blamed for a bad outcome.

- Before adding a rule, name the failure it prevents. If you cannot name one, the
  rule is a preference, not a control: do not add it.
- Before removing or weakening a rule, check whether it still fires. Look for the
  last case where it changed the outcome, in the task notes or the session
  transcript. A rule that has not fired in recorded memory is a candidate for
  removal, not a reason to keep it.
- When a rule is blamed for a bad outcome, decide which: the rule is wrong, or it
  was not applied. Rewriting a correct rule that was skipped does not fix the
  skip, and usually costs more than the original failure.
- Record the decision in `decisions/` when the change is deliberate, including a
  decision not to add a rule. See `QUALITY.md` for the record format.

Evidence comes from what is already recorded: task files, checkpoint notes, and
session transcripts the host keeps. Do not build a separate collection mechanism
for this, and do not store transcripts in project memory.
