---
name: refactor
description: "Manual workflow: safely refactor code without changing external behavior."
---

# /refactor

Use when the user explicitly invokes `/refactor <target>`.

Rules:
1. Define behavior that must remain unchanged.
2. Inspect existing tests.
3. Make small mechanical changes.
4. Avoid public API changes unless requested.
5. Run tests/checks.
6. Summarize before/after and risks.

If behavior changes are needed, use `/develop` instead.
