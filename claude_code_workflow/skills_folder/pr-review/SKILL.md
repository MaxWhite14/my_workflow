---
description: "Review changes against git diff (staged + uncommitted) for correctness, scope, security, and PR readiness."
---

# /pr-review

Use when the user explicitly invokes `/pr-review`.

Reviews changes against git diff — what is staged or uncommitted relative to the base branch.

Do:
1. Read relevant `.project-context`.
2. Run `git status` and `git diff` (staged + unstaged).
3. Check:
   - diff matches the intended change and nothing more;
   - no secrets or credentials present;
   - no debug/print statements left in;
   - no merge conflict markers;
   - public API changes are intentional;
   - correctness, edge cases, backward compatibility;
   - test coverage for changed code;
   - security-sensitive paths (auth, input, SQL, shell, filesystem).
4. Do not edit code unless explicitly asked.
5. Separate blocking issues from suggestions.

## Output

```md
### pr-review verdict
Approved / Changes requested

### Blocking issues
[list or "none"]

### Suggestions
[list or "none"]

### Notes
[anything the author should be aware of]
```
