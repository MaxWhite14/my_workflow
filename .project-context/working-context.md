# Workflow kit context

- Purpose: portable instructions for Codex, Claude Code, Cursor and ZCode; version in VERSION.
- Canonical policies, skills, profiles and installation guide: shared/.
- Working mode: head + worker swarm per shared/SWARM.md (installed as
  .agent-workflow/SWARM.md); scouts/builders/checkers, head evaluates and integrates.
- Generator: sync_kit.py. Security script source: claude_code_workflow/scripts_folder/.
  ZCode role source: glm_workflow/agents_folder/.
- Generated bundles: codex_workflow/, claude_code_workflow/, cursor_workflow/, glm_workflow/.
- This repository also uses Codex: AGENTS.md, .agents/skills/, .agent-workflow/,
  .codex/scripts/. Refresh installed copies after canonical changes using INSTALL.md;
  preserve the repository section in AGENTS.md and actual checks.json.
- Local required checks: `python3 -B .agent-workflow/scripts/run_checks.py` runs
  kit consistency and unittest discovery. Python 3.9+, standard library only.
- Existing CI additionally checks syntax and secrets; SAST is advisory.
- Instructions/catalog tests do not prove model behavior or native host loading.
  SCENARIOS.md contains practical agent evaluations. No application tests live here.
- Private task checkpoints: .project-context/local/tasks/. Legacy memory remains
  ignored; only this newly reviewed context file is exempted in .gitignore.
