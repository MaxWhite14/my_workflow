---
name: browse
description: "Research the web for current, best-practice, and most practical approaches to the user's request, then summarize into a brief that can feed /develop."
---

# /browse

Use when the user explicitly invokes `/browse <topic or feature idea>`.

Goal: go to the internet, figure out what the *current* and *practical* best approach
is for the request, and produce a decision-ready brief. This does NOT write product
code — its output is meant to feed `/develop`.

---

## 1. Frame the question

Restate the request as a concrete research question. If it is too broad to research
usefully, narrow it with 1–2 assumptions (stated) or ask one clarifying question.

## 2. Research (use web tools)

Use the available web search / fetch tools. Gather from **multiple independent
sources**, preferring:

- **Recent** material — note publication dates; today is the reference point. Flag
  anything that looks stale or superseded (deprecated APIs, old major versions).
- **Authoritative** sources — official docs, maintainers, well-known practitioners —
  over random blogs; corroborate blog claims against primary sources.
- **Practical** signal — real-world usage, trade-offs, pitfalls, not just marketing.

Cross-check: when sources disagree, say so and explain the trade-off rather than
picking silently. Do not invent facts or URLs.

## 3. Synthesize

Compare the viable approaches on: maturity, fit for this project's stack
(read `.project-context/` if present), complexity, maintenance, and risk.

---

## Output

```md
## Research brief: <topic>

### Question
[the concrete question researched + any stated assumptions]

### Recommended approach
[1–3 sentences: what to do and why it's the best practical fit]

### Alternatives considered
| Approach | Pros | Cons | When to prefer |
|---|---|---|---|

### Practical notes & pitfalls
- [versions, gotchas, deprecations, gotcha config, perf/security caveats]

### Fit for this project
[how it maps to the current stack / constraints, or "n/a"]

### Sources
- [title — URL — date/freshness]

### Suggested next step
Run `/develop <refined task>` using the recommended approach, or `/browse` deeper on <open question>.
```

Keep it decision-ready: short, sourced, honest about uncertainty.
