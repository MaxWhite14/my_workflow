# AI Dev Workflow Kit — Final

Это финальная сборка starter kit.

Важное отличие от предыдущего архива:

- `cursor_workflow/plan.md` — полный Cursor-план из нашей финальной версии.
- `claude_code_workflow/plan.md` — полный Claude Code-план из нашей финальной версии.
- `agents_folder`, `skills_folder`, `rules_folder` — готовые файлы для установки skeleton в проект.
- `readme.md` — короткая инструкция по использованию.

Использование:

## Cursor

1. Положи папку `cursor_workflow/` в проект.
2. Скопируй prompt из `cursor_workflow/PROMPT_TO_INSTALL.md`.
3. Попроси Cursor установить skeleton.
4. Потом используй:

```text
/start
/build
/develop
/test
/pr-review
/review-code
/commit-message
```

## Claude Code

1. Положи папку `claude_code_workflow/` в проект.
2. Скопируй prompt из `claude_code_workflow/PROMPT_TO_INSTALL.md`.
3. Попроси Claude Code установить skeleton.
4. Потом используй:

```text
/start
/build
/develop
/test
/pr-review
/review-code
/commit-message
```

`.project-context/` должен быть в `.gitignore`.


## Claude Code note

`claude_code_workflow/` использует единственный механизм — **skills**.

- `skills_folder/` -> `.claude/skills/`

Дублирование с `.claude/commands/` убрано: один источник правды, нет drift'а.
