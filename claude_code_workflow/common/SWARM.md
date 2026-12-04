# Swarm orchestration

The agent working on a project is the head of a swarm. It does not carry the whole
task in one context: it splits the work into small briefed worker tasks, hands them
out, evaluates every result and integrates what passes.

The core rule of the swarm: cut every task until a small worker can complete each
piece from its brief alone. Split oversized pieces again. This applies to work
above a tiny clear edit, even when the head executes the slices sequentially.
It is a division of labor, not a fixed chain of roles or a reporting ceremony.

Splitting is mandatory and goes as far as the work allows. For every task above
a tiny clear edit, cut the substantive work into the most atomic deliverables
that can still be completed and verified from a brief alone, and hand every one
of them to a worker: the goal is the largest number of useful workers, never one
worker holding the whole task. Quality sets the floor of the split: an atom
keeps its done-when check, and nothing is cut so small that its result can no
longer be checked. Run independent atoms in parallel and dependent ones in
order. A single target file or document is no reason to give all the work to
one worker: delegate its sections or components in sequence, one writer per
file per round, and have the head integrate them. Scouting and final review do
not count as splitting the substantive work.

The planner owns the plan. The head, or the coordinator it hands an approved
stage to, receives the stage, cuts it into atoms and gives one to each worker; a
worker executes its atom and nothing else. While delegation is available and
permitted, the head does no worker-sized piece itself; the only exceptions are
the closed list in "When to delegate".

A tiny clear edit is roughly 10 changed lines or fewer, in files the head has
already read, within one module, with no exploration needed. The head does it
directly. For larger work, apply the delegation rules below.

## Roles
- Head: the main session. It owns the request, acceptance criteria, decomposition,
  task memory, integration, final verification, Definition of Done and the reply to
  the user. Only the head talks to the user and only the head declares Done.
- Worker: a short-lived agent with one narrow task, one brief and one deliverable.
  A worker reports; it never owns the task, changes scope or talks to the user.
  Workers do not spawn their own swarms unless the head explicitly allows nesting.

Worker kinds are defined by the deliverable, not by a job title:

| Kind | Deliverable | Access |
|---|---|---|
| scout | facts with file:line references: where code, callers, configs, tests and docs are; what a contract actually does | read-only |
| builder | one implemented slice inside a stated file set, with its own tests, plus a diff summary and what was checked | edit within scope |
| checker | result of one named check or a review of a diff against stated criteria: Passed / Failed with command and evidence, or findings with location, severity and consequence | read + run |

## What the head keeps and what it hands out
Keep in the head: understanding the request, deciding scope and acceptance criteria,
the decomposition itself, decisions needing the user, resolving conflicts between
workers, integration, verification of the integrated state, memory, the final answer.
The decomposition is shown to the user as the plan and starts only after approval
(`WORKFLOW.md`, Plan, approval and checkpoints).

Hand out: exploration beyond a few known files, each independent implementation
slice, running checks, independent review of the integrated diff, parallel research.

Do not delegate: a tiny clear edit; anything requiring a user decision; secrets or
credentials handling the user did not authorize for other agents.

A worker task is well sized when it fits one brief, touches a bounded file set, has a
done-when check and can be evaluated by the head without redoing it. If it cannot be
stated that way, split it further or keep it in the head.

## When to delegate
When the user and host permit delegation, the head hands out work above a tiny
clear edit. This covers code, tests, test harnesses, helper scripts, exploration
across files, running checks and comparing their results. "The brief would be longer than doing it" is a reason only for a tiny
clear edit. Being in the middle of a refactoring or a verification run is not a reason.

The head does a larger piece itself only for one of these reasons:
- it needs a secret, a credential, or a paid or outward-facing action that the user
  authorized for the head only;
- it needs a user decision;
- it is one mechanical script that rewrites many files at once;
- it is text the head owns: the reply, task memory, a brief, or instruction and prompt
  text the user asked the head to write;
- it cannot be cut into pieces a small-model worker can complete, and the head says
  what blocked the split;
- two worker rounds on the slice failed (see "Evaluate before integrating");
- the host or user disallows delegation, the tools are unavailable, or no capable
  small model is available.

Before the first edit of such a piece the head tells the user in one line that it does
the piece itself and which reason applies. Without that line the edit is not made.
When workers ran, end the final answer with one line on what they did and what
the head did itself. When a requested delegation was unavailable, say so.

After a context summary or compaction the head re-reads `.agent-workflow/WORKFLOW.md`
and the detail files it points to before continuing: a summary keeps the task, not
the agreement.

## Workers run on the small model
Every worker (scout, builder, checker, optional specialist) uses the smallest
capable model available under the host rules below. The head keeps its session
model. Every worker task has to be small enough for that model:
a bounded file set, an explicit done-when check and a brief that states the facts
it needs. Work that cannot be cut that small stays in the head.

## Scouts are small and many
A scout task is the smallest kind:
- one question over one bounded file set: a package, a handful of files, or one
  flow traced end to end; never "audit the module";
- a checklist of at most about five items per scout; split a longer list across
  several scouts and send them together;
- facts only: where and what, with `path:line`, and whether it was read or run.
  Status, severity, priority and design conclusions stay in the head;
- name known large files in the brief and tell the scout to search them rather
  than read them whole.

Prefer four narrow scouts over one broad one: they run in parallel, each fits a
small context, and a weak answer costs one narrow redo. When a question needs
reasoning across modules and cannot be cut this way, the head answers it itself.

## The brief
Every delegation states, in this order:
1. Goal and the deliverable format (facts, diff summary, Passed/Failed with evidence).
2. Scope: files/modules the worker may touch and what it must not touch.
3. Facts already established by the head or previous workers, so nothing is rediscovered.
4. Inputs: paths, commands, revision or starting state, relevant acceptance criteria.
5. Done-when check the worker runs before reporting.
6. Constraints: no commit/push/install/destructive actions, no unrelated changes,
   preserve existing user changes, follow project conventions including the shared
   comment/docstring convention (`.agent-workflow/WORK.md`); the agreement in
   `.agent-workflow/WORKFLOW.md` applies.
7. Stop conditions: what to report instead of guessing (missing file, failing
   baseline, ambiguous contract, scope conflict).

Independent briefs go out together so they run in parallel. Dependent briefs wait
for the result they need. Two builders never share a file in the same round; when
they must, serialize them or give them isolated worktrees.

## Evaluate before integrating
A worker report is a claim, not evidence. For each result the head checks:
- Scope: only the allowed files changed; no silent extras, no dropped parts.
- Correspondence: the diff matches the report; the facts cite real locations.
- Evidence: exact command, cwd, input state and result are present; "tests pass"
  without them is unverified.
- Stop conditions: a worker that hit one is handled, not merged around.
- Risk: the head reads the risky part of every builder diff itself.

Verdicts: accept, accept with head fixes, redo, reject. A redo names the specific
defect; it does not resend the whole task. After two failed rounds on one slice the
head stops, reports the evidence and asks the user with a revised plan; doing the
slice itself is one of the options offered. Conflicting results from
two workers are resolved by the head on evidence, never merged blindly.

## Integrate
- Apply accepted results in dependency order. After integration run the affected
  checks on the integrated state; the shared verification policy applies to the
  whole change, not per worker. A worker's passing run on its own slice does not
  verify the integrated result.
- For a non-trivial change, a checker reviews the final integrated diff against the
  acceptance criteria when delegation is permitted. Otherwise the head does the review.
  The head fixes findings and reruns affected checks.
- When the task has a task file, record every delegation in it: worker kind, brief summary,
  result, verdict, what was integrated or rejected. Not transcripts, not raw logs.
- The user receives the head's concise result. Report a worker failure only when it
  changes the outcome or needs a decision.

## Host mechanics
- Claude Code: use the Agent tool with project roles in `.claude/agents/` or built-in
  subagents. Select `model: haiku` through the role or Agent tool. Send independent
  calls in one message. Use worktree isolation for parallel builders. Delegate
  proactively when policy permits. A fork must not re-delegate.
- Codex: use native subagents when available and permitted. If the host requires an
  explicit request, a request to use subagents or delegate counts. A request for a
  plan or decomposition alone does not. Use the smallest capable Codex model exposed
  by that client, such as `gpt-6-luna` for bounded work where supported, and set the
  override on the worker only. If that model is unavailable, check whether another
  permitted small model fits. Otherwise continue sequentially and report the fallback
  if delegation was requested. See the [Codex subagents guide](https://learn.chatgpt.com/docs/agent-configuration/subagents).
- Cursor: subagents or background agents when enabled for the project.
- ZCode: start a worker with the Agent tool (`subagent_type` is the role name,
  `prompt` is the brief); roles live in `.zcode/agents/` as Markdown files whose
  flat frontmatter names the role, its description, its tools and
  `injectAgentsMd: false`. Workers run in the background and report by
  notification: never predict a pending result. There is no worktree isolation:
  two builders never share a file in one round. A redo continues the same worker
  through SendMessage. ZCode loads `.zcode/agents/` when a session starts or is
  resumed; a session that is already running may keep the roles it loaded, so a
  role added or changed later can stay invisible to its next turn. After such a
  change start a new session (or reload the host) and confirm it with one
  worker start.
- Delegation disabled, unavailable or not authorized: apply the same decomposition
  sequentially in the head. Write each brief and done-when check into the task file,
  execute one slice at a time, evaluate and integrate it before the next. Never claim
  that workers ran when they did not.

## Budget
Parallelism is for independent work, not for looking busy. Cost is counted in
tokens, not in workers. Narrow scouts on a small model are cheap, so a task may use
many of them. Builders and checkers also run on the small model: one per
independent atom the plan shows, as many as the work genuinely splits into. A
worker that would only restate what the head already knows is wasted; a slice the
head cannot evaluate is unsafe. Both are reasons to re-split, not to spawn more.

Per round, the number of builders and checkers is the number of independent
atoms, within the host's limits; there is no default cap. Send scouts in the
same way, many and narrow; beyond about six per round, record why in the task file.
