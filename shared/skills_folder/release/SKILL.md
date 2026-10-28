---
name: release
description: "Prepare an authorized release with version, compatibility notes and verified readiness."
---

# release

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Inspect the project's release procedure, changes since the prior release and required CI evidence.
2. Prepare requested version/changelog/release notes, distinguishing breaking changes and migration steps.
3. Verify version consistency and applicable packaging checks; reuse valid artifacts when allowed.
4. Publish, tag, push or deploy only when authorized for those actions. Preparation alone is not a release.
5. Record the actual resulting state and unresolved blockers without marking unshipped work shipped.
