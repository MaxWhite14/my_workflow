---
name: refactor
description: "Restructure code while preserving observable behavior, protected by characterization and regression checks."
---

# refactor

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Define what must stay compatible: API, outputs, errors and side effects. Inspect existing tests and valid baseline evidence.
2. Add characterization tests where the affected behavior lacks protection. Explain unavailable baseline checks.
3. Refactor in coherent steps, each a builder brief with its file set and the contract to preserve; parallel builders never share a file. Evaluate each result against the contract, integrate, then run targeted checks on the integrated state after changes that can affect behavior; avoid repeating unchanged checks.
4. Review the diff against the original contract and check affected callers/integrations. Do not silently expand into behavior changes.
5. Save task checkpoints and changed architecture facts. Unverified required behavior prevents Done.
