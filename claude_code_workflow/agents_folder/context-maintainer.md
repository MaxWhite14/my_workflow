---
name: context-maintainer
description: Use for creating and updating .project-context files after /develop, /pr, /start, or /build.
tools: Read, Edit, MultiEdit, Write, Grep, Glob, LS, Bash
---

# Project memory
Follow the memory rules in `.agent-workflow/WORKFLOW.md` and `.agent-workflow/MEMORY.md` for all task types.
Checkpoint unfinished work in `.project-context/local/tasks/<id>.md`; preserve
other tasks and user notes. Update shared facts only when changed. Keep secrets,
raw logs and full diffs out of memory. Distinguish implemented, verified and shipped.
Return only material changes or missing facts; no separate multi-section report.
