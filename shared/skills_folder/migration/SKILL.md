---
name: migration
description: "Implement a schema or data migration with compatibility, verification and recovery considerations."
---

# migration

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Inspect current schema, data assumptions, migration tooling and consumers.
2. Define forward/backward compatibility, data preservation and rollback or recovery strategy; resolve material irreversible choices before execution.
3. Implement and test on isolated representative data: upgrade, constraints, old/new consumers and rollback where supported.
4. Check idempotency/retry behavior and locking or downtime risks when relevant. Do not run against production without authorization.
5. Review and checkpoint results, remaining risks and exact next steps. A successful unit test alone does not verify a data migration.
