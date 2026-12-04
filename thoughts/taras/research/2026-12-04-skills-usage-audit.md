---
date: 2026-12-04T13:40:00+01:00
researcher: Claude (with Taras)
git_commit: 81611ca
branch: main
repository: desplega-ai/ai-toolbox
topic: "Skills usage audit: how the ai-toolbox plugins are used across 3 months of sessions"
tags: [research, cc-plugin, base, skills, hooks, context-warn, spike, cleanup]
status: complete
autonomy: critical
last_updated: 2026-12-04
last_updated_by: Claude
---

# Skills audit: ai-toolbox plugins, Sep to Dec 2026

Scope: 819 Claude Code transcripts from 2026-09-02 to 2026-12-04 (older ones are gone). 260 are sessions Taras drove. 559 are delegated children or SDK runs.

Counts are exact. The spike and context-hook classifications come from six Sonnet readers over truncated prompts. Treat those as estimates.

One limit: a skill that another skill reads as a file leaves no load record.

## 1. What you use

Loads = Skill tool calls plus slash commands, both forms of the same skill added.

| Skill | Loads | Note |
|---|---|---|
| delegate-work | 86 | 65 loads have empty args. You still type models by hand in 8+ sessions. |
| researching | 48 | Steady each month. |
| file-review | 47 | At least 14 windows closed with no comments. |
| brainstorming | 46 | Steady each month. |
| planning | 44 | 168 plan files written, 23 more in `plans-yolo`. |
| engineering-standards | 27 | 24 of them in delegated children. Works as designed. |
| code-reviewing | 26 | Mostly inside unattended implement runs. |
| tackle-gh-comments | 23 | 18 in October, 1 since babysit-pr exists. |
| reviewing | 22 | Docs review. Often answered with "auto-apply". |
| one-shot | 21 | Scope gate overridden in 5+ sessions ("dude just one shot both"). |
| implementing | 20 | Plus 15 `/implement-plan` commands. |
| comms | 17 | Plus asd-ste100: 25. |
| babysit-pr | 15 | New in November, adopted at once. |
| v-planning / v-implementing | 9 / 7 | Falling: 2 each in November. |
| learning | 6 | |
| questioning | 6 | All in October. None since. |
| continue-handoff | 6 | |
| qa | 2 | Both before November. |
| improve-agents-md | 1 | |
| wts | 2 | But "in a wt" appears in 22 sessions, done with raw git. |
| tdd-planning, verifying, script-builder, design-docs | 0 | |
| commands `commit`, `run-phase`, `bu-auto-instrument`, `verify-plan`, `create-tdd-plan` | 0 | |

Of 109 edit-heavy sessions, 83 used a desplega skill. The other 26 are ops, UI iteration, and small fix PRs.

Sub-agents: 1,116 `Agent` calls and 466 T3 `delegate_task` calls. Only 22 `phase-running` agents. T3 delegation replaced phase-running in November.

## 2. Context hook

### Data

- 155 context asks: yolo 99 (64%), continue 45 (29%), hand off 9 (6%).
- The ask fires at 350k on a 1M window. Yolo sessions end at a median of 496k. Only 6 of 97 passed 800k.
- About 56 asks came mid-step and 35 at a boundary between steps.
- About 40% of the sessions with an ask held unrelated topics. In about a quarter, the work after the ask was a new topic.
- The stop hook blocked 109 times. The 200k warning fired 203 times with no visible effect.
- The hook says "avoid /compact". You ran `/compact` about 200 times in 51 sessions. 76 sessions were auto-compacted.
- The ask repeats: side chats ask again after the main thread chose yolo.

Your real handoff is different from the hook's:

- "give me a prompt for a new session" in 12+ sessions.
- "Implement in a fresh session" picked 8 times from plan-end menus.
- When you did pick "hand off", `continue-handoff` followed both times.

How you start a new topic inside a session: "also", "thinking...", "btw", "in parallel", "quick q", or a pasted screenshot or error.

### Proposal

1. Delete the 350k ask, the stop block (`stop_confirm.py`), and the 200k warning.
2. Add one silent note at 500k and one at 750k. The note tells the model:
   - Mid-step: say nothing.
   - At the next boundary (phase committed, PR open, topic change): if the session holds 2+ unrelated topics, list them and give a ready prompt for each new session.
   - Single topic: one line with the usage, no question.
3. Keep a real ask only above 800k.
4. Remove the "avoid /compact" text.
5. In T3 sessions, the split can offer to launch the new thread directly.

Open point: the hook cannot count topics. The model must judge. A cheap extra signal is a topic-opener word ("btw", "in parallel", "unrelated") in the prompt when usage is above 300k.

## 3. Spikes

### Data

The word "spike" appears in 48 prompts: 1 in September, 12 in October, 26 in November, 9 in four days of December. The readers found about 35 spikes. No skill covers them. `delegate-work` or `one-shot` runs them when you name one.

Common shape:

1. You ask right after a discussion (brainstorm, research, or plan), not as a first prompt.
2. It runs in a background worktree or a delegated thread. Often one per option, in parallel.
3. Some use real infra: a Hetzner box, a local model run.
4. You want numbers, a report, a clickable HTML mockup, or a draft PR.
5. You decide in chat or through an ask.
6. Most get promoted to a plan or PR. Few are dropped.

Problems seen:

- Mockups were 48k of a PR's 72.8k added lines (dropped on 10-22).
- Spike files reached a public PR ("did you ensure no leaking of info / data was there?").
- 35 worktrees were left over ("why tf we have 35 wts?").
- Results have no fixed place.

### Proposal: new `spike` skill

- Input: one question, one stop rule, a time or money cap.
- Runs in an isolated `spike/<slug>` worktree, in the background. Parallel fan-out when there are several options.
- UI mode: N static HTML variants with a comment tool.
- Output: `thoughts/<user>/spikes/<date>-<slug>.md` with the verdict, the numbers, and what to keep. (`validate-thoughts.py` must accept `spikes/`.)
- Explicit end: promote (to a plan, a one-shot, or a draft PR) or drop (remove worktree, branch, and infra).
- Rules: spike files never enter the feature PR. Leak check before any push.
- Brainstorming, researching, and planning offer "spike it" as a next step.

## 4. Other proposals

### New

- **`handoff`**: one skill that writes a self-contained prompt for a new session or thread. Optional file in `thoughts/.../handoffs/`. It replaces the `context-handoff` agent and `continue-handoff`.
- **`land`**, or an end state in babysit-pr: push to a PR (40 sessions), merge queue or merge (49), back to main with worktree cleanup (21), commit and push (31).

### Update

- **implementing / planning**: drop "commit after each phase?" (21 of 22 yes). Default autonomy to Critical (20 of 35 answers). An arg can override.
- **ask-user**: 22% of answers are free text (525 of 2,386). You often ask "what is A4?" or "wdym with 1?". Options must be self-contained, with no bare label references. Long question forms go to file-review, as you asked on 12-02.
- **delegate-work**: model names are stale (you say "astra 6.2" and "sol 6.2", the matrix says gpt-6-astra and gpt-6.1-sol). Add T3 `delegate_task` routing.
- **file-review**: stop auto-opening it in critical and autopilot modes.
- **one-shot**: loosen the scope gate.
- **implementing / one-shot**: add a screenshot self-check for UI phases. UI taste is your largest friction group ("super ugly", "texts are not readable", scrollbars, tooltips).
- **Unattended runs**: a short status line per phase. You typed "status?", "ping", or "continue" in 57 sessions.

### Remove or merge

- Zero loads: tdd-planning, verifying, script-builder, design-docs. Commands: `commit`, `run-phase`, `bu-auto-instrument`, `verify-plan`, `create-tdd-plan`.
- Near zero: qa (2), improve-agents-md (1), questioning (6, none since October), v-plan and v-implement (2 each in November).
- qa and verifying: fold one evidence step into the end of implementing. "e2e" appears in 57 sessions, always ad hoc.
- tackle-gh-comments: fold into babysit-pr.
- `desplega:feedback` duplicates `radical-candor:feedback`.
- phase-running and step-running: legacy in T3 sessions.
- Plugins brain, oapi, remarkable, swarm, and teams are not installed on this machine.

Check before cutting: design-docs may be read as a file by researching and planning.

### Candidates for CLAUDE.md, not skills

- Backward compatibility: asked in 18 sessions.
- No leaks, anonymize: 9 sessions.
- "send a task to the lead": 20 sessions.

## 5. Suggested order

1. Context hook (clearest data, smallest change).
2. `spike` skill.
3. Constant-answer questions (commit per phase, autonomy).
4. `handoff` and `land`.
5. Removals.

## 6. Decisions (Taras, 2026-12-04, file-review + follow-up questions)

Approved:

- Context hook: delete the 350k ask, the stop block, and the 200k warning. Add the silent note at 500k and 750k with the topic-split proposal at a boundary. Real ask only above 800k. Drop the "avoid /compact" text.
- New skills: `spike`, `handoff` (replaces the `context-handoff` agent and `continue-handoff`), `land` (or a babysit-pr end state).
- delegate-work: update to the latest models. Add T3 `delegate_task` routing.
- Question defaults: drop "commit after each phase?". Default autonomy to Critical with an arg override.
- Smaller updates: ask-user self-contained options, file-review not auto-opened in critical or autopilot, looser one-shot gate, screenshot self-check for UI phases, status line per phase in unattended runs.

Remove:

- Plugins: brain, oapi, remarkable, swarm, teams, wts, radical-candor (plus `radical-candor-workspace`). desplega stays as the main plugin, with file-review next to it.
- Tool: the `wts/` CLI folder.
- desplega skills and their commands: tdd-planning, verifying, script-builder, design-docs, qa, questioning, improve-agents-md, v-planning, v-implementing, step-running.
- tackle-gh-comments: fold into babysit-pr, then delete.
- Zero-use commands: `commit`, `run-phase`, `bu-auto-instrument`.
- qa replacement: one short evidence step at the end of implementing.

Next step: one plan through `/desplega:create-plan`, in four PRs (removals, context hook, spike skill, land + delegate-work + the rest).
