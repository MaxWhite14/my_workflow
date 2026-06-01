# Claude Code Workflow Kit

Эта папка содержит готовый workflow для Claude Code.

Механизм — **skills** (единственный источник правды). Дублирующий слой custom slash-commands убран.

## Куда копировать

```text
CLAUDE.md             -> <project-root>/CLAUDE.md
DEFINITION_OF_DONE.md -> <project-root>/DEFINITION_OF_DONE.md
agents_folder/*       -> <project-root>/.claude/agents/
skills_folder/*       -> <project-root>/.claude/skills/
scripts_folder/*      -> <project-root>/.claude/scripts/
```

Добавить в `.gitignore`:

```gitignore
.project-context/
.claude/tmp/
.claude/cache/
.claude/reports/
```

`.githooks/` — **не** игнорировать: хук коммитится, чтобы команда им делилась.

## Security enforcement (обязательно для 9/10)

Prompt-гейты держатся на дисциплине модели. Реальное принуждение дают два механизма:

```bash
# 1. Pre-commit хук — блокирует коммит с секретами локально
sh .claude/scripts/install_hooks.sh

# 2. CI — копируем workflow и делаем его required-чеком в branch protection
cp .claude/scripts/ci-security.yml .github/workflows/security.yml
```

- Хук гоняет `secret_scan.py --staged` перед каждым коммитом (обход: `git commit --no-verify`).
- CI гоняет gitleaks + `dependency_audit.py` на каждый PR. Сделайте job **required** в настройках ветки — тогда PR физически не смержить с секретом/уязвимостью.
- Опционально установите `gitleaks` и аудиторы (`pip-audit`, `cargo-audit`, `govulncheck`) для более глубокой проверки; без них работает regex-fallback.

## Команды

Skills создают slash-команды:

```text
/start
/build
/develop
/test
/pr-review        # ревью изменений против git diff
/review-code      # ревью файла/кода локально, без git
/commit-message
/debug
/refactor
/security-review
/docs
/release
/pr
/migration
/performance
/dependency-update
/api-contract
/ci-cd
/browse           # ресёрч в интернете: актуальные best-practice подходы, фидит в /develop
/help             # список команд с кратким описанием
```

## Основной цикл

```text
/start <описание проекта>
/build
/develop <задача>
/pr-review            # или /review-code для точечной проверки
/pr
```

## Почему только skills

- Один источник правды — нет drift'а между `commands/` и `skills/`.
- Skills бандлят скрипты (`scripts_folder/`) рядом с командой.
- Portable: формат `SKILL.md` работает в Claude Code и Agent SDK.
- Progressive disclosure: в контексте висит только имя+описание, тело грузится по требованию.

Все skills вызываются явно (`/skill-name`) — в описаниях стоит «Use when the user explicitly invokes», поэтому модель не запускает пайплайны сама.
