---
name: develop
description: "Pipeline 1 — Development: clarify -> analyze -> plan -> implement -> tests -> code review. Does NOT produce PR artifacts — use /pr for that."
---

# /develop

Use when the user explicitly invokes:

```text
/develop <requested change>
```

Pipeline 1 — Development only. PR preparation is `/pr`.

---

## Step 0: Clarification

Ask upfront when: goal is ambiguous, success criteria unclear, tech choices affect scope, constraints unknown.
Do NOT ask when: task is clear, answer is in the codebase, a safe assumption works.

Ask all questions in one numbered list. Wait for answers.

During development: if unexpected architecture or multiple valid approaches found — stop and ask.

---

## Workflow

```text
clarify -> analyze -> plan -> develop -> tests -> [security review] -> code review -> update context
```

Rules:
1. Read `.project-context/`.
2. Select relevant roles from `.cursor/rules/agents/`.
3. Do not edit before Analyze and Plan are complete.
4. Make minimal targeted changes.
5. Add/update tests when behavior changes.
6. Run targeted checks first.
7. **Mandatory security review** when the diff touches auth/secrets/SQL/shell/filesystem/deserialization/crypto/network/user-input/dependencies: run `.cursor/scripts/secret_scan.py` + `.cursor/scripts/dependency_audit.py`, then `/security-review`. Unresolved Critical/High findings block code review. If no trigger applies, state so explicitly.
8. **Verify the change**: actually run it (app/server/CLI/function path), reproduce-then-confirm for fixes, exercise real output for features, capture evidence. Tests passing ≠ feature works. If not runnable here, say so and give manual steps.
9. Code review with reviewer role.
10. Use **memory** role at context update stage (see below).
11. Do not commit.
12. Do not produce PR description or commit message.

---

## Update project memory (context update stage)

Use the **memory** role. Briefly record what was done so the next session has context.

**Update:**
- `.project-context/changelog.md` — dated entry with 2–5 bullets (summary, files, tests/checks, risks).
- `.project-context/working-context.md` — architecture/flow sections only if behavior changed materially; optional draft before `/pr`.

**Keep it short:** facts only, no secrets, no full diffs.

**Durable “what shipped” entry** (Recent Changes + changelog) is finalized in `/pr` — even for direct push to `dev`/`prod`.

---

## Role selection

At Analyze stage, select roles and state reasons:

- planner: architecture, phased plan, ADR suggestions.
- backend: APIs, DB, auth, business logic.
- frontend: UI, components, client behavior.
- tester: tests and verification.
- devops: CI/CD, Docker, env.
- ml: models, inference, embeddings.
- analyst: data, metrics, reports.
- security-reviewer: auth, secrets, SQL, shell, input.
- memory: `.project-context/` updates at context update stage.

---

## Final output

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
Run `/pr` when ready to prepare the merge request and finalize Recent Changes.
```
