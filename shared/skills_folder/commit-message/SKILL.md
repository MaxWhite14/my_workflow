---
name: commit-message
description: "Suggest a concise conventional commit message for the intended staged or task changes."
---

# commit-message

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Inspect staged changes; if none, inspect the intended task diff and distinguish unrelated user edits.
2. Suggest one accurate Russian subject with an English conventional prefix, normally under 72 characters.
3. Add a body only when it explains a material compatibility or migration concern.
4. Do not include AI attribution or create a commit unless explicitly authorized.
