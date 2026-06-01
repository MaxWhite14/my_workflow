# Cursor Workflow Kit

Эта папка содержит готовый workflow для Cursor.

## Что внутри

```text
plan.md
readme.md
rules_folder/
agents_folder/
skills_folder/
scripts_folder/
PROMPT_TO_INSTALL.md
```

## Куда копировать

```text
rules_folder/*        -> <project-root>/.cursor_workflow/rules/
agents_folder/*       -> <project-root>/.cursor_workflow/rules/agents/
skills_folder/*       -> <project-root>/.cursor_workflow/skills/
scripts_folder/*      -> <project-root>/.cursor_workflow/scripts/
DEFINITION_OF_DONE.md -> <project-root>/DEFINITION_OF_DONE.md
```

После копирования структура проекта должна быть примерно такой:

```text
.cursor_workflow/
  rules/
    00-global.mdc
    10-routing.mdc
    20-review.mdc
    21-review-code.mdc
    30-testing.mdc
    40-pr-ready.mdc
    45-memory-update.mdc
    50-commits.mdc
    agents/
      manager.mdc
      planner.mdc
      backend.mdc
      frontend.mdc
      tester.mdc
      devops.mdc
      ml.mdc
      analyst.mdc
      memory.mdc
      deep_projects.mdc
  skills/
    start/
    build/
    develop/
    test/
    pr-review/
    review-code/
    commit-message/
    debug/
    refactor/
    security-review/
    docs/
    release/
    migration/
    performance/
    dependency-update/
    api-contract/
    ci-cd/
    browse/
    help/
```

Добавить в `.gitignore`:

```gitignore
.project-context/
.cursor_workflow/tmp/
.cursor_workflow/cache/
.cursor_workflow/reports/
```

`.githooks/` — **не** игнорировать: хук коммитится, чтобы команда им делилась.

## Security enforcement (обязательно для 9/10)

Prompt-правила держатся на дисциплине модели. Реальное принуждение дают два механизма:

```bash
# 1. Pre-commit хук — блокирует коммит с секретами локально
sh .cursor/scripts/install_hooks.sh

# 2. CI — копируем workflow и делаем его required-чеком в branch protection
cp .cursor/scripts/ci-security.yml .github/workflows/security.yml
```

- Хук гоняет `secret_scan.py --staged` перед каждым коммитом (обход: `git commit --no-verify`).
- CI гоняет gitleaks + `dependency_audit.py` на каждый PR. Сделайте job **required** в настройках ветки.
- Опционально установите `gitleaks`, `pip-audit`, `cargo-audit`, `govulncheck` для более глубокой проверки; без них работает regex-fallback.

## Основной цикл

```text
/start <описание проекта>     # для пустого проекта
/build                        # для существующего проекта
/develop <задача>             # analyze -> plan -> develop -> tests -> review
/test                         # отдельно прогнать проверки
/pr-review                    # заревьюить изменения против git diff
/review-code <файл>           # заревьюить файл/код локально, без git
/commit-message               # предложить человеческий commit message
```

## Дополнительные skills

```text
/debug              # разобраться с багом/ошибкой
/refactor           # безопасный refactor без изменения поведения
/security-review    # security-sensitive review
/docs               # обновить README/docs/API docs
/release            # release checklist, changelog, version bump plan
/migration          # DB/API/data migration plan and implementation
/performance        # profiling/performance improvement
/dependency-update  # безопасное обновление зависимостей
/api-contract       # проверка API contracts/schemas/backward compatibility
/ci-cd              # CI/CD, Docker, GitHub Actions, deploy pipeline
/browse <тема>      # ресёрч в интернете: актуальные best-practice подходы, фидит в /develop
/help               # список команд с кратким описанием
```

## Главное правило

Cursor должен работать по пайплайну:

```text
analyze -> agent selection -> plan -> develop -> tests -> review -> PR-ready summary
```

Не надо включать все роли always-on. `/develop` выбирает только нужные роли из `agents_folder`.
