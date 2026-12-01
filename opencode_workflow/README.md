# Astra → GLM в OpenCode

Astra согласует план и принимает результат. GLM 5.4 исполняет утверждённый этап
по правилам проектного SWARM.md. Роли GLM 5.3 Flash собирают факты, реализуют
изменения и проверяют результат. Весь цикл запускается одним OpenCode.

## Установка в проект через Astra

Откройте OpenCode в целевом проекте, выберите Astra и передайте ей этот запрос:

> Установи OpenCode workflow из https://github.com/MaxWhite14/my_workflow/tree/main/opencode_workflow по разделу «Установка в проект через Astra». Настрой запуск обычной командой opencode с Astra по умолчанию. Сохрани мои существующие настройки.

Порядок установки для Astra:

1. Получи каталог `opencode_workflow` из указанной ревизии. Если его ещё нет в
   целевом репозитории, скопируй каталог туда. Ключи и пользовательские
   конфигурации из исходного проекта не копируй.
2. Проверь существующие `AGENTS.md` и `.agent-workflow/`. Используй правила
   целевого проекта. Если правил воркфлоу ещё нет, перенеси нужные общие
   инструкции из `shared/` и добавь в `AGENTS.md` ссылки на
   `.agent-workflow/WORKFLOW.md` и `.agent-workflow/SWARM.md`.
3. Сгенерируй конфигурацию для установленной версии командой
   `python3 -B opencode_workflow/run.py --print-config`. Создай
   `opencode.json` в корне целевого проекта или добавь определения пяти
   ролей, глубину вложенности и выбор `astra-planner` в существующий
   `opencode.json` или `opencode.jsonc`. Сохрани настройки провайдеров,
   MCP и действующие ограничения доступа. Если имя роли совпало, сначала
   сравни определения.
4. Проверь загрузку ролей и предложи запустить бриф `opencode_workflow/smoke.md`.
   Если провайдер ещё не авторизован, попроси пользователя подключить его
   через OpenCode. После установки проект открывается обычной командой
   `opencode`. По умолчанию должен быть выбран `astra-planner`.

## Запуск

1. Подключите OpenAI с Astra и Z.AI Coding Plan через `opencode auth login`.
   Сверьте доступные идентификаторы через `opencode models | rg -i 'astra|glm'`.
2. Выполните из `my_workflow`. Для задач с правками передайте отдельный Git
   worktree целевого проекта, для разведки можно указать обычную рабочую папку.

   ```bash
   python3 -B opencode_workflow/run.py --dir /путь/к/worktree
   ```

По умолчанию используются `openai/gpt-6.2-astra`, `zai-coding-plan/glm-5.4`
и `zai-coding-plan/glm-5.3-flash`. Флаги `--astra-model`, `--glm-model` и
`--flash-model` позволяют подставить ID из вашего каталога. Поддерживаются
переменные `ASTRA_MODEL`, `GLM_MODEL`, `FLASH_MODEL`. Доступность зависит от
подключённых аккаунтов. Лаунчер определяет установленную версию OpenCode и
передаёт конфигурацию одному запуску. В OpenCode 2 используется `--standalone`,
в OpenCode 1 — `--pure`. Флаг `--astra-model` подставляет модель planner'а
(например, `zai-coding-plan/glm-5.4`); имя роли остаётся `astra-planner`.

Task OpenCode использует тот же worktree в дочерних сессиях. Координатор
режет этап на слайсы с непересекающимися файлами и запускает по разработчику
на слайс в одном раунде, вместе с независимыми задачами на чтение. Один файл —
один писатель, границы файлов задаёт бриф. Координатор ждёт всех писателей
раунда и только затем запускает следующих.

## Права

Shell по умолчанию запрещён всем ролям. Без запроса выполняются только
`pwd`, `git status`, `git status --short`, `git diff`, `git diff --stat`,
`git diff --check`, `git diff --name-only`, `git branch --show-current`,
`git rev-parse --show-toplevel`, `opencode --version`, `npm run test`,
`npm run test:api`, `npm run build --prefix frontend` и `npm run build` —
чтение состояния, тесты и сборка; у `flash-scout` нет и их, он только читает.
Каталоги вне проекта, `.env` и `.git` закрыты. Записывать файлы может только
`flash-developer`, остальные четыре роли только читают. Всё вне списка
блокируется без запроса. `git push` и `git pull` доступны только planner'у и
требуют подтверждения в TUI; воркерам они заблокированы. `DANGEROUS` в `run.py` —
справочник, в генерации он не участвует.

## Проверка цепочки

```bash
python3 -B opencode_workflow/run.py --dir . --brief opencode_workflow/smoke.md
```

В TUI откройте дочерние сессии и проверьте, что Astra вызвала
`glm-coordinator`, а тот вызвал `flash-scout` с моделью Flash. В OpenCode 1
в JSON-режиме видны события верхнего уровня. Возьмите ID сессии координатора из
`part.state.metadata.sessionId` события Task и посмотрите событие вызова Flash
через `opencode export <session-id> --sanitize`. Для диагностики ролей
доступны `--print-config` и `--debug-agent flash-scout`. В OpenCode 2
последняя команда выводит список всех агентов, потому что CLI 2.x использует
`debug agents`.

## Если планирует Codex

Передайте утверждённый бриф напрямую GLM 5.4. Он запустит те же роли Flash,
а Codex проверит итоговый diff.

```bash
python3 -B opencode_workflow/run.py --entry glm \
  --dir /путь/к/worktree --brief /путь/к/брифу.md
```

Команды вне списка в разделе «Права» блокируются без запроса — в JSON-режиме это
ошибка `Permission denied`, в TUI тоже без карточки. Для задач, которым нужны только
чтение, тесты и сборка, подходит JSON-режим. Лаунчер не включает `--auto`.

[OpenCode 1.18.15 Task](https://github.com/anomalyco/opencode/blob/v1.18.15/packages/opencode/src/tool/task.ts)
· [Z.AI Coding Plan](https://docs.z.ai/devpack/tool/opencode)
· [Модели OpenCode](https://opencode.ai/docs/console/models)
