---
description: Run a time-boxed spike that answers one question and ends with a report
model: inherit
argument-hint: "[question or idea]"
---

# Spike

A thin wrapper that invokes the `desplega:spike` skill. The skill answers one question with the least work, in an isolated worktree.

## When Invoked

1. **ALWAYS invoke the `desplega:spike` skill:**
   - Read `${CLAUDE_PLUGIN_ROOT}/skills/spike/SKILL.md` and follow every step. Do not use the Skill tool for this. This command has the same name as the skill, so the Skill tool returns this text, not the skill file.
   - Use the full argument string as the request
   - Let the skill frame, isolate, run, report, and end the spike

2. **If no question is given:**
   - Use AskUserQuestion: "Which question should the spike answer?"

## Example Usage

```
/spike can cc-notch read the cost from ccusage?
/spike which is faster for 1e6 integers in python: sorted() or list.sort()? cap: 5 minutes
/spike do 3 variants of the settings page as static HTML
```
