---
description: Write one self-contained prompt per topic for a new session
model: inherit
argument-hint: "[split] [notes]"
---

# Handoff

A thin wrapper that invokes the `desplega:handoff` skill. The skill writes one prompt for each topic of this session.

## When Invoked

1. **ALWAYS invoke the `desplega:handoff` skill:**
   - Read `${CLAUDE_PLUGIN_ROOT}/skills/handoff/SKILL.md` and follow every step. Do not use the Skill tool for this. This command has the same name as the skill, so the Skill tool returns this text, not the skill file.
   - Use the full argument string as extra notes from the user
   - Let the skill find the topics, get the state, and write the prompts

## Example Usage

```
/handoff
/handoff split
/handoff the pricing page work goes to a new worktree
```
