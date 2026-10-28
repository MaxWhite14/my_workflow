# Development agreement

Applies to every task, including ordinary language requests and specialized skills.
User scope and project-specific requirements take precedence. Specialized skills add
task procedures; they do not replace this testing, memory, or communication policy.

## Work and communication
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
- Work as the head of a swarm per `.agent-workflow/SWARM.md`: above a tiny clear
  edit, split the work into small briefed worker tasks (scouts, builders, checkers),
  send independent ones out in parallel, evaluate every result against its brief
  and evidence, and integrate only what passes. Scope, decomposition, integration,
  verification of the integrated state, memory and the user reply stay in the head.
  This is not a fixed chain of roles; where the host offers no delegation, apply the
  same decomposition sequentially and never claim that workers ran.
- Do not commit, push, publish, deploy, or perform destructive actions without
  authorization covering that action. Existing authorization remains valid.

## Verification
- Before changing behavior identify observable acceptance criteria and map each to
  an existing/new test or another concrete check. Cover the main path and relevant
  errors, boundaries, compatibility and permissions. Record intentional gaps.
- Bug fixes need a regression test that detects the original failure; demonstrate
  failing-before/passing-after when feasible. Do not use destructive resets.
- Test observable behavior with meaningful assertions. Do not weaken tests, suppress
  errors, or add tests merely to mirror implementation or increase a percentage.
- When porting logic from a prototype, notebook or another implementation, compare
  the port against its source programmatically; reading them side by side misses
  silently dropped conditions, especially one combined with another in a single
  expression. State which source conditions were dropped deliberately and why.
- Tests must exercise the shipped function. A test that re-implements the predicate,
  chunking or filter it checks stays green after the original changes.
- Express an invariant as an executable assertion on the path that relies on it,
  rather than as a comment or a docstring promise. A comment contradicted by the
  code is a defect: the code is the part that runs.
- For every guard, test the boundary case it exists to catch. A guard never
  exercised on its own failure mode is unverified, however obviously correct it
  reads, and anchors, encodings and units are where it usually fails.
- Use integration tests for changed component/API/database contracts and E2E for
  affected critical user paths where appropriate. Line coverage is diagnostic;
  follow existing thresholds, but never equate 100% coverage with correctness.
- Documentation-only changes need relevant content/link checks, not application
  tests or builds unless executable examples or generation are affected.
- Read real manifests and CI to choose commands. Run affected tests first, then
  relevant lint/type checks. Broaden for changed shared interfaces, dependencies,
  migrations, cross-module behavior, or uncovered integration risk.
- Build when compilation, bundling, packaging, generated output or deployment
  behavior is affected, including source changes. Reuse the existing dev server
  or artifacts when valid. Do not reinstall dependencies, clean caches, restart
  services or rebuild merely because a workflow stage/session changed.
- Inspect what each command already runs. Avoid separately repeating checks covered
  by an umbrella command. Passing integration/E2E evidence may also satisfy runtime
  verification; do not repeat the same scenario manually without a concrete reason.
- Reuse a successful check only when its evidence and relevant inputs remain valid:
  source and test contents (including uncommitted/untracked files), command/options,
  configuration, dependencies, runtime/toolchain and relevant environment/services.
  A commit SHA alone is insufficient. If equivalence is uncertain, rerun.
- A worker's passing check covers its slice, not the integrated change. Verify the
  integrated state in the head before relying on it; see `.agent-workflow/SWARM.md`.
- Rerun affected checks after implementation or review fixes. Rerun an unchanged
  failing check only to test a hypothesis or investigate flakiness; record why.
  A changed vulnerability database or external service can invalidate old evidence.
- Record exact command, working directory, input revision/state, result, and
  relevant environment assumptions in local task memory. Use Passed / Failed /
  Not run / Skipped (reason). Label reused results with their original run and
  why still applicable; never describe reused evidence as a fresh run.
- Exercise changed runtime behavior through a relevant automated test or direct
  run. If unavailable, list unverified criteria and concrete manual steps.
- Review the final task diff including new files and surrounding callers; inspect
  meaningful security changes (auth, trust boundaries, input, SQL, shell, paths,
  secrets, deserialization, crypto, network). Run secret checks for code/config
  changes; dependency audits when manifests/locks change or an audit is due.
  Run installed scripts from the active tool's scripts directory.
- Unresolved critical/high security issues, failing required checks, and unverified
  mandatory criteria block Done/Ready. Documented failure is still a failure.
  Review may proceed to help diagnose incomplete work.
- CI required checks are independent enforcement for the candidate revision. Do
  not skip them because local evidence exists. Configure actual project checks;
  this kit's own tests do not test the application.

## Memory
- At task start read `.project-context/working-context.md`, the relevant
  `.project-context/local/tasks/<task-id>.md`, and only needed reference files.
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
  migrations and ordinary requests, not only develop/loop. Abrupt termination
  may lose work since the last checkpoint; never promise automatic total recall.
- On resume reconcile branch, working tree and evidence before continuing. Do
  not repeat completed work or answered questions solely because chat was reset.
- Update durable facts only when they change; deduplicate existing notes. Record
  implemented, verified and shipped as distinct states. PR preparation is not
  shipment. Do not duplicate a changelog entry in develop and pr.
- Archive completed local tasks when needed; keep the working index short.
  Never store secrets, raw logs, full diffs or conversation transcripts.
- For analysis-only tasks, update local notes only when useful for continuation;
  avoid manufacturing project changes. When no memory fact changed, no write needed.
- Local notes do not travel to a new clone. For cross-machine handoff, explicitly
  prepare a sanitized shared handoff when requested; do not publish local notes
  or unignore legacy memory wholesale.

## Completion
Use `DEFINITION_OF_DONE.md` at completion. Report partial/blocked/unverified work
honestly with its next step. Do not print the checklist or declare Done merely
because a loop ended or the available environment cannot run checks.
