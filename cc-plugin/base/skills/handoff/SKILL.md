---
name: handoff
description: Write one self-contained prompt per topic, so that a new session can continue the work with no extra question. Use when the user says "give me a prompt for a new session", "hand off", "handoff", or "split this session", when the context hook note asks for prompts, or when the user invokes /handoff.
---

# Handoff

The user pastes each prompt into a new session. The new session has no access to this chat. It must start the work with no extra question.

## Step 1: Find the topics

A topic is one goal. List the topics of this session, one line for each topic. Give one prompt for each topic. If the user says "split", list all topics, also the topics that are done or parked.

## Step 2: Get the state

Get each fact from a command, not from memory:

- Repo and worktree: `git rev-parse --show-toplevel`
- Branch: `git branch --show-current`
- PR: `gh pr view --json url,state`
- Plan: the plan path, and the first phase that has unchecked boxes.

If a command does not give a fact, write `unknown`. Do not guess.

## Step 3: Write the prompts

Write each prompt in its own fenced `text` block. Use 25 lines or fewer. Use this order:

```text
Goal: <one sentence>
State: repo <abs path>, branch <name>, worktree <abs path>, PR <url>, plan <abs path>, next phase <N>
Decisions: <each decision, with its reason>
Ruled out: <each option that was rejected, with its reason>
Next step: <one concrete action>
Verify: <command that shows that the next step worked>
Constraints: <rules from the user for this work>
```

- If a desplega plan exists, start the prompt with `/desplega:implement-plan <plan path>`. Then add only the facts that the plan does not hold.
- If the state does not fit in 25 lines, write it to `thoughts/<username|shared>/handoffs/YYYY-MM-DD-<slug>.md` with `date` and `topic` frontmatter. The prompt then starts with "Read <abs path> first."
- Use absolute paths. Do not refer to this chat ("as discussed", "option 2").

## Step 4: Offer to start

If the harness has a tool that starts a new thread or session, ask the user with `AskUserQuestion` whether to start one for each prompt. Start nothing without a yes.

## Rules

- Do not continue the work of a topic in this skill. Write the prompts and stop.
- Do not write handoff files to `~/.claude/`. Use the `thoughts/` path above.
