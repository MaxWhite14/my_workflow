---
name: pr
description: "Pipeline 2 — PR preparation: pre-flight checklist -> final diff review -> PR description -> commit message. Run after /develop is complete."
---

# /pr

Use when the user explicitly invokes `/pr`.

Pipeline 2 — PR/Merge. Does NOT implement features. Run `/develop` first.

---

## Workflow

```text
pre-flight checklist -> final diff review -> PR description -> commit message -> update project memory -> [release notes]
```

Rules:
1. Verify all intended changes are implemented and reviewed.
2. Verify tests passed or failures are documented.
3. Use reviewer role for final diff check.
4. Use pr-writer role for PR description.
5. Suggest one human commit message — no AI boilerplate.
6. Use release-manager role for changelog entry only if it's a release PR.
7. Do not modify product code.
8. Do not commit.
9. **After pre-flight passes**, update project memory (see below) — even when pushing directly to `dev` without a GitHub PR.

---

## Update project memory (required)

Briefly record what shipped so the next session has context. Use the **memory** role.

**Update:**
- `.project-context/working-context.md` — architecture/flow sections if behavior changed; add one bullet to **Recent Changes** (date + 1–2 lines).
- `.project-context/changelog.md` — same change as a dated entry (create file if missing).

**Keep it short:** 2–5 bullets total; facts only, no secrets, no full diffs.

**Skip only when:** the session was review-only (`/pr-review` or `/review-code`) with no shipped code.

---

## Pre-flight checklist

- [ ] Implementation complete
- [ ] Tests passed (or failures documented)
- [ ] Code review done
- [ ] Security review done (if applicable)
- [ ] No debug code left
- [ ] No unrelated changes
- [ ] `.project-context/changelog.md` updated (or created)
- [ ] `.project-context/working-context.md` updated with brief **Recent Changes** entry

If any item fails: stop and report what is missing before proceeding.

---

## Final diff review

Check: diff matches intended change only; no secrets; no debug statements; no conflict markers; public API changes are intentional.

---

## Final output

```md
## PR ready

### Pre-flight
[checklist status — pass/fail per item]

### Diff review verdict
Approved / Issues found

### PR title
[title]

### PR description
[full description]

### Commit message
[message]

### Release notes (if applicable)
[entry]

### Project memory updated
- working-context.md: [yes/no — what changed]
- changelog.md: [yes/no — entry date]
```
