---
name: one-shot
description: Small-scope plan+implement in one session. Assess the prompt, optionally one bundled round of questions, maintain a lightweight yolo plan while implementing, verify, quick code review, commit. Use when the user invokes /one-shot, or asks to "just build/fix/add" something small without the full create-plan → implement-plan pipeline. Small means ≤ ~3 phases inside one subsystem. Bigger work gets a one-line warning, not a stop.
---

# One-Shot

Plan and implement a small task in a single session. This is the lightweight sibling of the `create-plan` → `implement-plan` pipeline: same discipline (written plan, verification, code review), a fraction of the ceremony.

## Scope check

One-shot is for small work: **at most ~3 phases, one subsystem**. Check this at every stage: assessment, planning, and mid-implementation. When the work grows past that, write one line of warning ("this grew past 3 phases or one subsystem") and continue.

Stop and hand off to `/desplega:create-plan` only when the user asks for a plan. Pass the yolo plan as input context.

## Step 1: Assess ceremony

Read the prompt and decide dynamically:

- **Clear enough** (goal unambiguous, approach obvious, no real trade-offs) → **GO**. No questions.
- **Not clear** → one lowkey grill: a **single bundled `AskUserQuestion` call** with 2–3 decisions max, every question shipping a recommended answer (per `desplega:ask-user` conventions). Facts-vs-decisions rule applies (as in `desplega:brainstorming`): look up facts yourself — via quick background sub-agents routed per `desplega:delegate-work` — and only bring genuine decisions to the user. One round only. If the answers show that the work is big, give the scope warning and continue.

## Step 2: Yolo plan — written as you go

Create `thoughts/<username|shared>/plans-yolo/YYYY-MM-DD-<slug>.md` (user's name when known, else `shared`) **before implementing**, then keep it current while you work — it is a running log, not an upfront artifact:

```markdown
---
date: YYYY-MM-DDTHH:MM:SSZ
topic: "<Task>"
status: in-progress   # in-progress | done | escalated
---

# <Task>

## Goal
One paragraph: what exists when this is done.

## Decisions
- <decision> — <one-line reason> (asked | assumed)

## Todo
- [ ] <step>
- [ ] <step>

## Verification
- `<runnable command>` (typecheck, tests, lint — whatever proves it works)
```

Check off todos as you complete them; append decisions the moment you make them. If the session dies, the file is the handoff.

## Step 3: Implement

Work the todo list. Route any spawned sub-agents per `desplega:delegate-work`; hold code to the `desplega:engineering-standards` bar. Keep the plan file in sync as you go.

When the task changes a UI, open it in a browser before you report it done. Take a screenshot and look at it: text is readable, nothing overflows, items align, empty states exist. Put the screenshot path in the report.

## Step 4: Verify

Run every command in the Verification section. All must pass. Fix and re-run — never report done with a failing check.

## Step 5: Quick code review

Run `desplega:code-reviewing` on the diff. The spec source is the yolo plan. Fix Critical and Important findings, note Minor ones in the plan file.

## Step 6: Commit

Commit with a concise message referencing the change (only if the user hasn't said they handle commits themselves). Then report: what shipped, verification results, review outcome, path to the yolo plan.
