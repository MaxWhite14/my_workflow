---
description: "Development pipeline: clarify -> analyze -> plan -> implement -> tests -> code review. Does NOT produce PR artifacts — use /pr for that."
---

# /develop — Implement a change

Use when the user explicitly invokes:

```text
/develop <requested change>
```

Goal: implement the requested change and leave the codebase in a reviewed, tested state.

```text
clarify -> analyze -> plan -> develop -> tests -> [security review] -> code review -> update context
```

PR preparation is a separate pipeline — run `/pr` when ready to merge.

---

## 0. Clarification

Before doing anything else, assess whether the task needs clarification.

**Ask upfront when:**
- The goal has more than one valid interpretation.
- Success criteria or definition of done is unclear.
- There are tech/approach choices that affect scope or risk.
- Backward compatibility or constraint requirements are unknown.
- The task touches multiple subsystems with unclear priority.

**Do NOT ask when:**
- The task is clear and unambiguous.
- The answer is derivable from the codebase or `.project-context/`.
- The question can be replaced by a safe stated assumption.

Format: ask all questions in a single numbered list. Wait for answers before proceeding.

**During development:** if you encounter unexpected architecture, ambiguous requirements, or multiple valid approaches with different risk profiles — stop and ask before continuing.

---

## 1. Analyze

Use the `architect` subagent.

Read `.project-context/` when it exists. Inspect relevant source files.

Required output:

```md
## Analyze

### Goal
### Relevant context read
### Relevant source files inspected
### Current behavior
### Affected files
### Risks
### Test strategy
### Assumptions
```

Gate: do not edit files until Analyze is complete.

---

## 2. Plan

Use the `architect` subagent when useful.

Required output:

```md
## Plan

### Implementation steps
### Expected files to change
### Test plan
### Rollback / compatibility notes
### Scope classification
Small / Medium / Large
```

Gate: do not implement until Plan is complete.

If scope is Large: propose a split; implement only the first safe slice unless the user explicitly asked for the full task.

---

## 3. Develop

Use the `implementer` subagent.

Rules:
- minimal targeted changes;
- no unrelated refactors;
- preserve public APIs unless required;
- follow conventions;
- no commits.

Gate: do not proceed until changed files are listed.

---

## 4. Tests

Use the `test-engineer` subagent.

- add/update relevant tests;
- run targeted tests first;
- run broader checks if feasible: lint, typecheck, unit tests, build.

Use `.project-context/commands.md` as command source, verify against actual config files.

If checks fail: inspect; fix if related to the change; report unrelated failures separately.

Gate: do not proceed to review if checks failed or were skipped without explanation.

---

## 4.5. Verify (run the change)

Tests passing ≠ feature works. Actually exercise the change:

- run the app / start the server / invoke the CLI or function path that the change affects;
- reproduce the original problem (for a fix) and confirm it is gone;
- exercise the new behavior (for a feature) and confirm the real output;
- capture concrete evidence: command + observed result, status code, screenshot, or log line.

If the change cannot be run in this environment, say so explicitly and state what manual
verification the user should do. Do not report a change as working on the basis of tests alone.

Gate: do not close `/develop` claiming success without either verification evidence or an
explicit "not verifiable here — manual steps: …" note.

---

## 5. Security review (mandatory when triggered)

Use the `security-reviewer` subagent. The review is **required, not optional**, if changes touch any of:

- auth, permissions;
- secrets / credentials;
- user input, SQL/query construction;
- shell execution, filesystem access;
- deserialization, crypto;
- external network calls;
- dependency/config changes.

When triggered:
1. run `.claude/scripts/secret_scan.py` and `.claude/scripts/dependency_audit.py`;
2. manual review per `/security-review`;
3. unresolved Critical/High findings block progress to code review.

If no trigger applies, state that explicitly and skip.

---

## 6. Code review

Use the `reviewer` subagent.

Review: full diff, correctness, edge cases, unrelated changes, backward compatibility, test adequacy.

If review finds issues, return to implementation and fix.

Gate: do not close `/develop` until review is complete.

---

## 7. Update context

Use `context-maintainer`.

Briefly record what was done so the next session has context.

**Update:**
- `.project-context/changelog.md` — dated entry with 2–5 bullets (summary, files, tests/checks, risks).
- `.project-context/working-context.md` — architecture/flow sections only if behavior changed materially.

**Keep it short:** facts only, no secrets, no full diffs.

**Durable “what shipped” entry** (Recent Changes + changelog) is finalized in `/pr` — even for direct push to `dev`/`prod`.

Update other context files only if materially changed: architecture, commands, dependencies, conventions, test strategy, known risks, decisions/ADRs.

Create an ADR when: architecture direction changes, major dependency introduced, data model changes significantly, public API changes, irreversible technical choice made.

---

## 8. Final development summary

End with:

```md
## Done

### What changed
### Files changed
### Tests/checks run

| Command | Status | Notes |
|---|---|---|

### Verified
[how the change was actually exercised + evidence, or "not verifiable here — manual steps: …"]

### Review verdict
### Known risks / follow-ups

### Project memory updated
- changelog.md: [yes/no — entry date]
- working-context.md: [yes/no — what changed]

### Ready for PR?
Yes — run `/pr` when ready to prepare the merge request and finalize Recent Changes.
```

Do not generate a PR description or commit message here — that is `/pr`'s job.
