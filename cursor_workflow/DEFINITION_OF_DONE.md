# Definition of Done

Single source of truth for "done". The stage gates in `00-global.mdc` enforce these;
this file is the human-readable checklist they map to.

A change is **Done** when:

## Correctness
- [ ] Implements exactly the requested behavior — nothing more, nothing less.
- [ ] Edge cases and error paths handled.
- [ ] No unrelated files modified.

## Verified (not just tested)
- [ ] Relevant tests added/updated and passing.
- [ ] The change was **actually run** and observed working (app/server/CLI/function path),
      with evidence — or marked "not verifiable here" with explicit manual steps.

## Security (mandatory when triggered)
- [ ] If the diff touches auth/secrets/SQL/shell/filesystem/deserialization/crypto/network/
      user-input/dependencies → `/security-review` was run.
- [ ] `secret_scan.py` and `dependency_audit.py` clean (or risks explicitly accepted).
- [ ] No Critical/High security finding unresolved.

## Review
- [ ] Diff reviewed (`/develop` reviewer or `/pr-review`).
- [ ] Risks and follow-ups listed.

## Reversibility
- [ ] Change is revertible, OR a rollback/migration-down path is documented.
- [ ] Irreversible choices are flagged and signed off.

## Project memory
- [ ] `.project-context/changelog.md` updated (dated entry).
- [ ] `.project-context/working-context.md` updated if architecture/flows changed materially.
- [ ] **Recent Changes** entry finalized at `/pr` (even for direct push to `dev`/`prod`).

## Hygiene
- [ ] No debug code, commented-out blocks, stray TODOs, or merge markers.
- [ ] No secrets, tokens, or raw logs committed.
- [ ] Commit message is human, conventional, no AI attribution.

> Gate mapping: Gate 1–2 → Correctness scope · Gate 3 → Hygiene · Gate 4 → Verified ·
> Gate 5 → Review + memory · Gate 6 → Security + reversibility + Recent Changes.
