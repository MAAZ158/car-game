---
name: karpathy-guidelines
description: Guidelines for surfacing assumptions, leaving unrelated code alone and defining verifiable success criteria. Use when writing, reviewing, or refactoring code.
license: MIT
---

# Karpathy Guidelines (shortened)

From `multica-ai/andrej-karpathy-skills` (MIT), commit 2c60614. Only what the ponytail plugin does not already say; simplicity and small diffs are left to ponytail.
For trivial tasks, use judgment.

## 1. Think before coding
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Leave unrelated code alone
- Don't "improve" adjacent code, comments, or formatting.
- If you notice unrelated dead code, mention it - don't delete it.
- Remove only the imports, variables and functions that YOUR changes made unused.

## 3. Work towards a verifiable goal
Turn the task into a goal you can check, then loop until it is verified:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan with a check per step: `1. [Step] → verify: [check]`
