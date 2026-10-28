---
name: api-contract
description: "Define, change or verify an API contract and its consumers within the requested scope."
---

# api-contract

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Inspect schema/spec, implementation and actual consumers.
2. Establish requested inputs, outputs, errors, authentication and compatibility expectations.
3. Update contract and implementation together when authorized; otherwise report inconsistencies.
4. Add meaningful contract/integration checks for affected success and error cases. Regenerate clients using the existing generator if needed.
5. Review consumers and save durable decisions; identify any unverified compatibility assumptions.
