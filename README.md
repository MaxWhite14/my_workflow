# AI Dev Workflow Kit

Готовый starter kit для стандартизированной AI-разработки в Cursor и Claude Code.

Внутри две версии:

```text
cursor_workflow/
claude_code_workflow/
```

Обе версии дают одинаковую ментальную модель:

```text
/start   -> 0-й этап для пустого проекта
/build   -> анализ проекта и создание .project-context
/develop -> analyze -> plan -> develop -> tests -> review -> PR-ready summary
/test
/pr-review     -> ревью изменений против git diff
/review-code   -> ревью файла/кода локально, без git
/commit-message
/debug
/refactor
/security-review
/docs
/release
/migration
/performance
/dependency-update
/api-contract
/ci-cd
/browse        -> ресёрч в интернете под фичу, фидит в /develop
/help          -> список команд с кратким описанием
```

## Как использовать

1. Скопируй нужную папку (`cursor_workflow/` или `claude_code_workflow/`) в проект.
2. Открой `readme.md` внутри выбранной папки.
3. Скопируй содержимое `agents_folder`, `skills_folder`, `scripts_folder` и, если есть, `rules_folder` в реальные папки инструмента.
4. Попроси Cursor/Claude Code:

```text
Read plan.md and install this workflow skeleton in the current repository.
Do not modify product code.
Do not make commits.
After installation, explain available commands.
```

5. Включи **security enforcement** (см. `readme.md` внутри набора): установи pre-commit хук (`install_hooks.sh`) и CI (`ci-security.yml`). Без этого гейты остаются только на уровне промптов.

## Security enforcement

Два реальных (не prompt-level) механизма:

- **Pre-commit хук** — `secret_scan.py --staged` блокирует коммит с секретами;
- **CI** (`ci-security.yml`) — gitleaks + `dependency_audit.py` на каждый PR, делается required-чеком в branch protection.

## Проверка консистентности кита

```bash
python3 validate_kit.py
```

Валидатор проверяет: у всех skills есть frontmatter, наборы claude/cursor согласованы по составу команд, нет ссылок на удалённые механизмы (`commands_folder`, `/review`), security-скрипты на месте.

## Важно

- `.project-context/` должен быть в `.gitignore`.
- Workflow-файлы (`.cursor_workflow/`, `.claude/`, `CLAUDE.md`) обычно можно коммитить.
- Агент не должен делать git commit без явной просьбы.
- Commit messages должны быть человеческими и без AI boilerplate.


## Claude Code note

`claude_code_workflow/` использует единственный механизм — **skills**.

- `skills_folder/` -> `.claude/skills/`

Дублирование с `.claude/commands/` убрано: один источник правды, нет drift'а.
