---
description: "Review a file or piece of code locally as-is — no git diff, no branch comparison."
---

# /review-code

Use when the user explicitly invokes `/review-code [file or description]`.

Reviews code as-is locally — no git diff, no branch comparison. Useful for reviewing a file, a function, or recently written code that may not be committed yet.

## Scope

If the user passes a file path or description — use that as the review target.

If no target is given — ask: "Which file or piece of code should I review?"

Do not infer scope from git history.

## Steps

1. Read the target file(s) in full.
2. Read relevant `.project-context` if available.
3. Review for:
   - correctness and logic errors;
   - edge cases and boundary conditions;
   - code clarity and naming;
   - test coverage (does it exist, is it adequate);
   - security issues (input validation, injection, secrets);
   - adherence to project conventions.
4. Do not edit code unless explicitly asked.
5. Separate blocking issues from suggestions.

## Output

```md
### review-code verdict
Looks good / Issues found

### Blocking issues
[list or "none"]

### Suggestions
[list or "none"]

### Notes
[anything worth flagging]
```
