---
name: dependency-update
description: "Manual workflow: update dependencies safely with compatibility and test checks."
---

# /dependency-update

Use when the user explicitly invokes `/dependency-update <package or scope>`.

Do:
1. Inspect current package manager and lockfile.
2. Check breaking changes when known from local docs/changelog if available.
3. Update minimal dependency set.
4. Run tests/build.
5. Report risks.
6. Do not upgrade unrelated packages.
