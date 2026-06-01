---
name: commit-message
description: "Manual workflow: suggest concise human commit messages for the current diff without creating commits."
---

# /commit-message

Use when the user explicitly invokes `/commit-message`.

Do:
1. Inspect current diff.
2. Infer main intent.
3. Suggest one concise human commit message.
4. If changes are unrelated, suggest split.
5. Do not create commit.
6. No AI boilerplate.
