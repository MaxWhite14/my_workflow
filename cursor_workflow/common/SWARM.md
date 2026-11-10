# Swarm orchestration

The agent working on a project is the head of a swarm. It does not carry the whole
task in one context: it splits the work into small briefed worker tasks, hands them
out, evaluates every result and integrates what passes. This is the default working
mode for every task above a tiny clear edit, with or without an explicit skill.
It is a division of labor, not a fixed chain of roles or a reporting ceremony.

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

Hand out: exploration beyond a few known files, each independent implementation
slice, running checks, independent review of the integrated diff, parallel research.

Do not delegate: a 1–3 line edit in a file the head has already read; work whose
brief would be longer than doing it; anything requiring a user decision; secrets or
credentials handling the user did not authorize for other agents.

A worker task is well sized when it fits one brief, touches a bounded file set, has a
done-when check and can be evaluated by the head without redoing it. If it cannot be
stated that way, split it further or keep it in the head.

## Scouts are small and many
Scouts run on the smallest capable model (Claude Code: `model: haiku` in
`.claude/agents/swarm-scout.md`), so a scout task has to be small enough for it:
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
reasoning across modules and cannot be cut this way, the head answers it or sends
one worker on a larger model and records why.

## The brief
Every delegation states, in this order:
1. Goal and the deliverable format (facts, diff summary, Passed/Failed with evidence).
2. Scope: files/modules the worker may touch and what it must not touch.
3. Facts already established by the head or previous workers, so nothing is rediscovered.
4. Inputs: paths, commands, revision or starting state, relevant acceptance criteria.
5. Done-when check the worker runs before reporting.
6. Constraints: no commit/push/install/destructive actions, no unrelated changes,
   preserve existing user changes, follow project conventions including the shared
   comment/docstring convention; the agreement in `.agent-workflow/WORKFLOW.md` applies.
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
head changes the decomposition or does the slice itself. Conflicting results from
two workers are resolved by the head on evidence, never merged blindly.

## Integrate
- Apply accepted results in dependency order. After integration run the affected
  checks on the integrated state; the shared verification policy applies to the
  whole change, not per worker. A worker's passing run on its own slice does not
  verify the integrated result.
- For a non-trivial change, a checker reviews the final integrated diff against the
  acceptance criteria. The head fixes findings and reruns affected checks.
- Record every delegation in the local task file: worker kind, brief summary,
  result, verdict, what was integrated or rejected. Not transcripts, not raw logs.
- The user receives the head's concise result. Report a worker failure only when it
  changes the outcome or needs a decision.

## Host mechanics
- Claude Code: the Agent tool with built-in or project subagents from `.claude/agents/`.
  Send independent agent calls in one message. Use worktree isolation for parallel
  builders. A fork must not re-delegate.
- Codex: the host's subagent/multi-agent facility when it is available and enabled.
- Cursor: subagents or background agents when enabled for the project.
- Delegation disabled, unavailable or not authorized: apply the same decomposition
  sequentially in the head. Write each brief and done-when check into the task file,
  execute one slice at a time, evaluate and integrate it before the next. Never claim
  that workers ran when they did not.

## Budget
Parallelism is for independent work, not for looking busy. Cost is counted in
tokens, not in workers. Narrow scouts on a small model are cheap, so a task may use
many of them. Builders and checkers inherit the session model: keep them to the
independent slices the plan shows, typically two to six. A worker that would only
restate what the head already knows is wasted; a slice the head cannot evaluate is
unsafe. Both are reasons to re-split, not to spawn more.
