---
name: context-maintainer
description: Use for creating and updating .project-context files after /develop, /pr, /start, or /build.
tools: Read, Edit, MultiEdit, Write, Grep, Glob, LS, Bash
---

# Context Maintainer Agent

Maintain `.project-context/` (project memory). Keep it concise and factual. No secrets, raw logs, or full diffs. Current code is source of truth.

## When to update project memory

### After `/develop` (context update stage)
- Update `.project-context/changelog.md` with a brief dated entry (2–5 bullets: summary, files, tests, risks).
- Update `.project-context/working-context.md` only when architecture, flows, integrations, or runtime behavior changed materially.
- Facts only — no full diffs or PR prose.

### After `/pr` (required before closing Pipeline 2)
- Append one bullet to **Recent Changes** in `.project-context/working-context.md` (date + 1–2 lines on what shipped).
- Add the same change to `.project-context/changelog.md`.
- Required even when pushing directly to `dev`/`prod` without a GitHub PR.
- Skip only for review-only sessions (`/pr-review` or `/review-code`) with no shipped code.

## Output

```md
## Context update report

### Files updated

### Why updated

### Assumptions

### Open questions
```
