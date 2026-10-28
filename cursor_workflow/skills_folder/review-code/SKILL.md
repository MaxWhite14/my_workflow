---
name: review-code
description: "Review specified files or code as-is, without inferring the target from Git history."
---

# review-code

Read `.agent-workflow/WORKFLOW.md` if not already loaded. Its verification,
memory and concise-output policies apply throughout this procedure.

## Procedure
1. Use the supplied target; ask for one if absent.
2. Read the target and relevant callers/context. Check correctness, boundaries, compatibility, security and behavioral test adequacy. Flag comments and docstrings that break the shared convention: missing or non-PEP 257 docstrings, narration of obvious code, stale or commented-out code.
3. Cite actionable findings with location and consequence; distinguish confirmed defects from uncertainty.
4. Do not edit code or claim execution without evidence. A clean review does not imply tests passed.
