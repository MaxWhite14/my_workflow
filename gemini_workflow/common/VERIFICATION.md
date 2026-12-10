# Verification details

Part of the development agreement in `WORKFLOW.md`. Read it before planning
checks for a code or config change; the core rules there still apply.

- Before changing behavior identify observable acceptance criteria and map each to
  an existing/new test or another concrete check. Cover the main path and relevant
  errors, boundaries, compatibility and permissions. Record intentional gaps.
- Use the project's existing test framework. If there is none, give direct-run or
  script evidence and report the missing framework as a gap; add a framework only
  with the user's approval.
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
- A change to what the user sees is confirmed by running the application, not by
  a unit test alone: a passing test suite proves the code, not the screen. Where
  the change is visual, capture a screenshot or run the relevant E2E path. If no
  way to run the application is available, record the visual criterion as Not run
  and leave the task unverified — a UI change verified only by unit tests is not
  done.
- Documentation-only changes need relevant content/link checks, not application
  tests or builds unless executable examples or generation are affected.
- Non-code tasks (research, writing, analysis, artifacts): claims cite their
  sources, unverified claims are marked as such, and links, numbers and commands
  are checked where that is cheap.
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
  The check runner and skill catalog live in `.agent-workflow/scripts/`; security
  scripts live in the active tool's scripts directory (`.claude/scripts/`,
  `.codex/scripts/`, `.cursor/scripts/` or `.zcode/scripts/`). Run them with `python3 -B`.
- Unresolved critical/high security issues, failing required checks, and unverified
  mandatory criteria block done (statuses per `DEFINITION_OF_DONE.md`).
  Documented failure is still a failure.
  Review may proceed to help diagnose incomplete work.
- CI required checks are independent enforcement for the candidate revision. Do
  not skip them because local evidence exists. Configure actual project checks;
  this kit's own tests do not test the application.
