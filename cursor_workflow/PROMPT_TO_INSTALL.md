# Prompt для Cursor

Скопируй этот prompt в Cursor Agent/Composer после того, как положишь kit в проект.

```text
Read ai-dev-workflow-kit-final-v4/cursor_workflow/plan.md (or cursor_workflow/plan.md) and install this workflow into the current repository.

Target paths for Cursor IDE:
- .cursor/rules/
- .cursor/rules/agents/
- .cursor/skills/
- .cursor/scripts/

Copy from:
- */cursor_workflow/rules_folder/
- */cursor_workflow/agents_folder/
- */cursor_workflow/skills_folder/
- */cursor_workflow/scripts_folder/

After copy, rewrite `.cursor_workflow/` path mentions in installed files to `.cursor/` so rules and skills resolve correctly.

Do not modify product code.
Do not install dependencies.
Do not make commits.
Ensure .gitignore includes: .cursor/, .project-context/, and the kit folder(s).

After installation:
- explain Pipeline 1 (/develop) vs Pipeline 2 (/pr);
- explain clarify policy (00-global.mdc, not a separate /clarify skill);
- list available slash commands;
- offer to enable security enforcement: run `.cursor/scripts/install_hooks.sh` (pre-commit secret scan) and copy `.cursor/scripts/ci-security.yml` to `.github/workflows/security.yml`;
- do not commit.
```
