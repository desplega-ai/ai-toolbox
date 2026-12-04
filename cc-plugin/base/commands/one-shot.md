---
description: Plan and implement a small task in one session with a lightweight yolo plan
model: inherit
argument-hint: "[task]"
---

# One-Shot

A thin wrapper that invokes the `desplega:one-shot` skill: small-scope plan+implement in one session.

## When Invoked

1. **ALWAYS invoke the `desplega:one-shot` skill:**
   - Read `${CLAUDE_PLUGIN_ROOT}/skills/one-shot/SKILL.md` and follow every step. Do not use the Skill tool for this. This command has the same name as the skill, so the Skill tool returns this text, not the skill file.
   - Pass the task description (the full argument string)
   - Let the skill assess ceremony, maintain the yolo plan, implement, verify, review, commit

2. **If no task provided:**
   - Use AskUserQuestion: "What should I build? (Keep it small: ≤ ~3 phases, one subsystem.)"

3. **Scope reminder:** if the work grows past ~3 phases or a second subsystem, the skill writes one line of warning and continues. It stops and hands off to `/desplega:create-plan` only when the user asks for a plan.

## Example Usage

```
/one-shot add a --json flag to the stats command
/one-shot fix the off-by-one in the pagination cursor and add a regression test
/one-shot rename the `sync` config key to `mirror` across the CLI
```
