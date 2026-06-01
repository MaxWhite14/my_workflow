# Prompt для Claude Code

```text
Read claude_code_workflow/plan.md and install this Claude Code workflow skeleton in the current repository.

Create or update:
- CLAUDE.md
- .claude/agents/
- .claude/skills/
- .claude/scripts/

Use the files from:
- claude_code_workflow/agents_folder/
- claude_code_workflow/skills_folder/
- claude_code_workflow/scripts_folder/

Do not modify product code.
Do not install dependencies.
Do not make commits.
Add .project-context/, .claude/tmp/, .claude/cache/, .claude/reports/ to .gitignore if missing.

After installation:
- inspect the diff;
- explain available slash commands;
- offer to enable security enforcement: run `.claude/scripts/install_hooks.sh` (pre-commit secret scan) and copy `.claude/scripts/ci-security.yml` to `.github/workflows/security.yml`;
- suggest a human commit message;
- do not commit.
```
