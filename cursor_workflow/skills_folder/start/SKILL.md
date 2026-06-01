---
name: start
description: "Manual workflow: initialize project context, product brief, roadmap, backlog, and bootstrap checklist from a new project idea."
---

# /start

Use when the user explicitly invokes:

```text
/start <project description>
```

Goal: initialize a new or empty project before code exists.

Do:
1. Parse product idea, users, MVP, non-goals, constraints.
2. Create `.project-context/`.
3. Create project brief, roadmap, backlog, bootstrap checklist, initial decisions.
4. Mark assumptions and open questions.
5. Do not create product code unless explicitly asked.
6. Do not install dependencies.
7. Do not commit.

Final output:

```md
## /start completed
### Project summary
### MVP direction
### Context files created
### Open questions
### Recommended next step
```
