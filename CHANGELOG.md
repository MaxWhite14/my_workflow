# Changelog — AI Dev Workflow Kit

Versioned with [SemVer](https://semver.org/). This tracks the kit itself, not projects that install it.

## [1.1.0] — 2026-06-01

### Added
- **`/browse`** — web research skill: finds current, authoritative, practical approaches for a request, cross-checks sources, and outputs a decision-ready brief that feeds `/develop`.
- **`/help`** — concise catalog of all workflow commands grouped by purpose.

Both sets stay in parity (20 skills each).

## [1.0.0] — 2026-06-01

First consolidated, enforced release. Both `claude_code_workflow/` and `cursor_workflow/`
are in parity (validated by `validate_kit.py`).

### Added
- **Memory-update rule**: short context saved to `.project-context/` on every `/develop` and `/pr` (Claude step 7 / `45-memory-update.mdc`).
- **Split review**: `/review` → `/pr-review` (against git diff) and `/review-code` (file/code locally, no git).
- **Mandatory security review** gate: required when the diff touches auth/secrets/SQL/shell/filesystem/deserialization/crypto/network/user-input/dependencies.
- **Security scripts**: `secret_scan.py` (gitleaks + regex fallback, `--staged` mode), `dependency_audit.py` (npm/pip/cargo/go).
- **Real enforcement**: pre-commit hook + `install_hooks.sh`, and `ci-security.yml` (gitleaks + dependency audit + semgrep SAST) for required CI checks.
- **Verify step** in `/develop`: run the change and capture evidence, not just tests.
- **SemVer + rollback plan** in `/release`.
- **Definition of Done** (`DEFINITION_OF_DONE.md`) — single checklist the stage gates map to.
- **`validate_kit.py`** — self-consistency check (frontmatter, claude/cursor parity, drift, scripts).

### Changed
- **Claude: skills-only.** Removed the duplicated `commands_folder/`; `.claude/skills/` is the single source of truth. Richer command content migrated into skills.
- Expanded thin Claude subagents (`reviewer`, `security-reviewer`, `architect`) into structured prompts with checklists and severity output.
- `plan.md` (both sets) carries a canonical-status banner; it is a historical design doc, superseded by `readme.md` + skills/rules.

### Security
- Secrets are blocked at commit (hook) and at PR (CI required check), independent of model behavior.
