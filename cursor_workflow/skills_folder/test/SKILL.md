---
name: test
description: "Manual workflow: run relevant project checks for the current diff or requested area."
---

# /test

Use when the user explicitly invokes `/test`.

Do:
1. Read `.project-context/commands.md` and `test-strategy.md`.
2. Inspect current diff.
3. Choose narrowest useful checks.
4. Run targeted tests first.
5. Report exact commands and honest statuses.
6. Do not auto-fix unrelated issues.

Statuses:
- Passed
- Failed
- Not run
- Skipped
