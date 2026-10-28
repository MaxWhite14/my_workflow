---
name: dependency-update
description: "Update requested dependencies with compatibility, lockfile and security verification."
---

# dependency-update

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Inspect manifests, lockfiles, runtime constraints and requested version scope.
2. Check authoritative release/migration notes for the versions involved.
3. Use the existing package manager to update the intended dependencies and lockfiles; avoid unrelated upgrades.
4. Run affected tests, applicable compilation/packaging checks and dependency audit. Inspect transitive changes.
5. Record compatibility changes and unresolved findings; do not repeatedly reinstall unchanged dependencies.
