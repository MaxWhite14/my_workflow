# Project workflow

Read `.agent-workflow/WORKFLOW.md` before task work. It defines shared
verification, memory, completion and concise-response requirements.
Apply it to ordinary requests as well as explicit skills.
Select relevant enabled skills yourself using `.agent-workflow/SKILL_ROUTING.md`;
include compatible personal/project skills, without asking the user to route.
Work as the head of a swarm per `.agent-workflow/SWARM.md`. The core rule: split
work above a tiny edit into bounded tasks a small worker can
complete. Evaluate each result and integrate what passes; keep scope, integration,
final verification and the reply in the head.
Use the model rules and exceptions in `.agent-workflow/SWARM.md` when delegating.
When delegation is unavailable or disallowed, work sequentially.
Use `DEFINITION_OF_DONE.md` for completion; do not print its checklist.

## Plan first

Before a task above one step, show a short plan and wait for the user's
approval. Then work one stage at a time: do not act on findings made on
the way; at the end of the stage report what is done, the findings with a
proposal for each, your questions, and ask before the next stage. Stop at
once only when the direction changes. Details:
`.agent-workflow/WORKFLOW.md`, "Plan, approval and checkpoints".

## Автоматическая делегация в GLM-5.4 из Codex

При работе в Codex/Astra по умолчанию передавай самостоятельную часть содержательной задачи в GLM-5.4 через MCP-инструмент `zcode_glm.ask_glm` (`mcp__zcode_glm__ask_glm`). Выбери конкретную подзадачу, например поиск причины ошибки, разбор реализации или проверку предлагаемого изменения. Вызывай инструмент без отдельного напоминания пользователя. Простые вопросы и однозначные мелкие правки выполняй напрямую.

В `project` передавай абсолютный путь к корню проекта, над которым работаешь. В `prompt` укажи цель, нужные файлы, границы работы и ожидаемый результат. Для продолжения той же подзадачи передавай возвращённый `session_id`. Делегируй в пределах полномочий исходной задачи и соблюдай явные указания пользователя. Это правило выбора исполнителя относится к ведущему сеансу Codex; оно не запускает повторную делегацию из GLM.

Ведущий сеанс проверяет ответ GLM по коду или тестам и отвечает за итог. Если MCP недоступен или вызов отклонён, продолжай доступную работу самостоятельно и сообщи о сбое, если он повлиял на результат.
