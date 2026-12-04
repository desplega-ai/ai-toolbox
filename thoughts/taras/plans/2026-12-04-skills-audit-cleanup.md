---
date: 2026-12-04
author: Claude (with Taras)
topic: "Skills audit follow-up: removals, context hook rework, spike/handoff skills, babysit-pr land"
status: completed
autonomy: critical
commit: per-phase
research: thoughts/taras/research/2026-12-04-skills-usage-audit.md
---

# Skills Audit Follow-up Implementation Plan

## Overview

Apply the decisions of the 2026-12-04 skills usage audit to this repo. Remove what is not used, rework the context hook, add the `spike` and `handoff` skills, and extend `babysit-pr` to land a PR.

- **Motivation**: 3 months of sessions show 10 unused skills, a context ask that gets "yolo" 64% of the time, and about 35 spikes with no skill.
- **Related**: `thoughts/taras/research/2026-12-04-skills-usage-audit.md` (section 6 holds the approved scope), `cc-plugin/base/`, `.claude-plugin/marketplace.json`

## Current State Analysis

Paths are relative to the repo root. Bare paths that start with `skills/`, `hooks/`, `commands/`, `agents/`, or `scripts/` are under `cc-plugin/base/`. The `desplega` plugin is `cc-plugin/base`, version 2.9.0 (`cc-plugin/base/.claude-plugin/plugin.json`). It has no second manifest.

**Plugins and tools to remove**

- `.claude-plugin/marketplace.json:16-55` lists 9 plugins. The `desplega` and `file-review` entries (the latter at `:26-30`) stay. Seven go: `agent-swarm` (folder `swarm`), `wts`, `brain`, `remarkable`, `teams`, `oapi`, `radical-candor`.
- `cc-plugin/base/skills/feedback` is a **git symlink** to `../../radical-candor/skills/feedback`. Deleting `cc-plugin/radical-candor` first leaves it dangling.
- `cc-plugin/radical-candor-workspace/` is local only (`.gitignore:10`), not tracked.
- `wts/` has no publish workflow and no importer. References: `README.md:25,109-112`, `CLAUDE.md:24,61-64`.
- The `teams` hooks run in this repo through `.claude/settings.local.json:8,26,34` (local file, not tracked), plus permissions at `:77-81`.
- Docs that list the removed plugins: `README.md:56-84`, `CLAUDE.md:13,32-36`, `docs/agent-plugins.md:7-90`.
- The `brain/` and `oapi/` tool folders are separate from the plugin folders and stay.

**Skills and commands to remove, and their consumers**

- `design-docs`: `skills/planning/SKILL.md:31`, `skills/researching/SKILL.md:57`, `skills/code-reviewing/SKILL.md:36`, `skills/one-shot/SKILL.md:55`.
- `qa`: `skills/implementing/SKILL.md:144`, `skills/planning/SKILL.md:59`, `skills/planning/template.md:69-73`, `skills/phase-running/SKILL.md:72`, `skills/reviewing/SKILL.md:54,79,228-232`.
- `verifying` and `/verify-plan`: `skills/code-reviewing/SKILL.md:70`, `skills/implementing/SKILL.md:196`, `skills/reviewing/SKILL.md:226-232`.
- `v-implementing`, `step-running`, `/run-step`: `skills/delegate-work/SKILL.md:12,124`, `skills/code-reviewing/SKILL.md:64`.
- `script-builder`: `skills/delegate-work/SKILL.md:45`.
- `/run-phase`: `skills/phase-running/SKILL.md:29`.
- `wts:wts` check: `skills/implementing/SKILL.md:57-65`.
- `tackle-gh-comments`: `babysit-pr` depends on it. `skills/babysit-pr/SKILL.md:8,38,89` and `skills/babysit-pr/scripts/pr-state.ts:25` import `../../tackle-gh-comments/scripts/gh-pr-comments.ts`.
- `cc-plugin/base/README.md:87-143` (command and skill tables) and `:193-247` (flow diagram) list all of them.

**Context hook**

- `hooks/context_state.py:180-196` `classify`: on a 1M window, warn above 200k, severe above 350k, yolo above 500k. On a smaller window, warn at 40% and severe above 60%.
- Messages: `context_state.py:222` (warn), `:231` (severe, forces an ask), `:242` (yolo tier), `:251` (soft line), `:257` (stop block).
- `hooks/stop_confirm.py` blocks the stop at severe. It is registered at `cc-plugin/base/.claude-plugin/plugin.json:40-47`.
- The hooks have no tests.

**Skills to update**

- Commit question: `skills/planning/SKILL.md:20-24`, `skills/implementing/SKILL.md:71-77`.
- Autonomy question: `commands/create-plan.md:16-23`, `commands/research.md:17-24`.
- file-review opens by default "unless Autopilot": `skills/planning/SKILL.md:56`, `skills/implementing/SKILL.md:28,203-205`, `skills/researching/SKILL.md:18,162-164`, `skills/reviewing/SKILL.md:14,252-254`, `skills/brainstorming/SKILL.md:14,143-145`. `skills/comms/SKILL.md:54` uses `timeout: 600000`.
- one-shot hard scope gate: `skills/one-shot/SKILL.md:10-17,24`, `commands/one-shot.md:18,20`.
- `skills/implementing/SKILL.md` has no rule for UI checks and no status rule for Autopilot.
- `skills/ask-user/SKILL.md` has no rule about numbered references or free-text answers.
- `skills/delegate-work/SKILL.md:8,20-28,36-55,78,91,120` names Fable 5.1, gpt-6.1-sol, gpt-6-astra. `scripts/codex-exec.sh:72-73` defaults to `gpt-6.1-sol`. It has no T3 routing.
- Handoff: `agents/context-handoff.md` writes to `~/.claude/hand-offs/<workdir>/`. `commands/continue-handoff.md` reads from there. Two handoff files are pending there now.
- `babysit-pr` has `--merge` (`SKILL.md:66,217-221`) but no merge-queue wording and no cleanup after the merge.
- `hooks/validate-thoughts.py:41-50` has no `spikes` and no `handoffs` folder.

**Learning that applies** (`thoughts/taras/learnings/2026-04-28-planning-skill-overhaul.md`): a format change in one skill breaks its consumer skills unless both change in the same commit.

## Desired End State

- The marketplace offers two plugins: `desplega` and `file-review`.
- `cc-plugin/base` has 17 skills: ask-user, babysit-pr, brainstorming, code-reviewing, comms, delegate-work, engineering-standards, feedback, handoff, implementing, learning, one-shot, phase-running, planning, researching, reviewing, spike.
- No file refers to a removed skill, command, or agent.
- The context hook never forces a question below 80% of the window and never blocks a stop.
- `/desplega:spike`, `/desplega:handoff`, and `/desplega:land` exist and are documented in `cc-plugin/base/README.md`.
- `desplega` is at version 3.3.0.

Verify with the commands in **Quick Verification Reference** and the **Manual E2E** section.

## What We're NOT Doing

- No change to the file-review binary or its plugin.
- No migration of old documents. `validate-thoughts.py` keeps the `qa/`, `questions/`, `design-docs/`, and DAG plan patterns so that old files in other repos stay editable.
- No topic-opener word heuristic in the hook. The model judges the topics.
- No `npm deprecate` of `@desplega.ai/wts` and no change to the `brain/` or `oapi/` tools.
- No numeric benchmark matrix for the new models in `delegate-work`. No routing for `gpt-6.1-terra` (role not known).
- No drop of the "Workflow fan-out?" question (13 yes, 6 no: not a constant answer).
- No rewrite of `~/.claude/CLAUDE.md`.

## Implementation Approach

- Four PRs, in this order: removals, context hook, spike, then handoff + land + small updates. Each PR bumps the plugin version.
- Removals go first so that later phases edit fewer files.
- Every consumer skill changes in the same commit as the skill it depends on.
- Skill text follows `desplega:engineering-standards`: the smallest text that changes the behavior. New skills stay under about 100 lines.
- New prose for agents (skill text, hook messages) goes through `asd-ste100` Strict mode.
- Each phase works in a worktree from latest `main` and ends with `babysit-pr`.

## Quick Verification Reference

- JSON manifests parse: `python3 -c "import json;json.load(open('.claude-plugin/marketplace.json'));json.load(open('cc-plugin/base/.claude-plugin/plugin.json'))"`
- No dangling symlinks: `find cc-plugin -type l ! -exec test -e {} \; -print` (expect no output)
- Hooks compile: `python3 -m py_compile cc-plugin/base/hooks/*.py`
- Hook tests (from Phase 2): `python3 -m unittest discover -s cc-plugin/base/hooks -p 'test_*.py'`
- babysit-pr tests: `bun test cc-plugin/base/skills/babysit-pr/scripts/`
- Plugin loads: `claude --plugin-dir cc-plugin/base -p "List the desplega skills you can see, one per line."`

---

## Phase 1: Removals (PR 1, desplega 3.0.0)

### Overview

The repo has two plugins (`desplega`, `file-review`), no `wts/` tool, and 10 fewer skills and 11 fewer commands in `cc-plugin/base`. No file refers to a removed item.

### Changes Required:

#### 1. Move the feedback skill into base
**File**: `cc-plugin/base/skills/feedback`
**Changes**: `git rm cc-plugin/base/skills/feedback` (the symlink), then `git mv cc-plugin/radical-candor/skills/feedback cc-plugin/base/skills/feedback`. In the moved `SKILL.md:19`, change `radical-candor:feedback` to `desplega:feedback`. Fix `cc-plugin/base/README.md:140` ("bundled from the radical-candor plugin").

#### 2. Delete plugins and the wts tool
**File**: `cc-plugin/{brain,oapi,remarkable,swarm,teams,wts,radical-candor}`, `wts/`
**Changes**: `git rm -r` each folder. Delete the local folder `cc-plugin/radical-candor-workspace` with `rm -rf` (not tracked).

#### 3. Marketplace and repo docs
**File**: `.claude-plugin/marketplace.json`, `README.md`, `CLAUDE.md`, `docs/agent-plugins.md`
**Changes**: Remove the 7 plugin entries by name (`marketplace.json:16-55`). Keep the `desplega` and `file-review` entries: `file-review` sits inside that range. Remove the rows, install lines, and structure lists for the removed plugins and for `wts` (`README.md:25,56-84,109-112`, `CLAUDE.md:13,24,32-36,61-64`). In `CLAUDE.md:40`, drop the "root `plugin.json`" sentence (only swarm and wts had one). In `docs/agent-plugins.md`, remove the rows and steps for removed plugins and keep the `desplega` and `file-review` content.

#### 4. Delete skills and commands in base
**File**: `cc-plugin/base/skills/`, `cc-plugin/base/commands/`
**Changes**: `git rm -r` the skills `tdd-planning`, `verifying`, `script-builder`, `design-docs`, `qa`, `questioning`, `improve-agents-md`, `v-planning`, `v-implementing`, `step-running`. `git rm` the commands `create-tdd-plan`, `verify-plan`, `script-builder`, `qa`, `question`, `improve-agents-md`, `v-plan`, `v-implement`, `commit`, `run-phase`, `bu-auto-instrument`.

#### 5. Consumer skills
**File**: `cc-plugin/base/skills/{planning,implementing,phase-running,one-shot,researching,code-reviewing,reviewing,delegate-work}/`
**Changes**:
- `planning/SKILL.md`: remove Setup step 4 (design docs, `:31`) and close-out step 4 (QA doc, `:59`). `planning/template.md`: remove the `### QA Spec (optional):` block (`:69-73`).
- `implementing/SKILL.md`: remove the wts check (`:57-65`) and the QA Doc step (`:144`). Replace the `/verify-plan` offer (`:196`) with one evidence step: "Before the final report, run the feature once end to end (CLI walkthrough, API call, or browser). Put the command output or the screenshot path in the report."
- `phase-running/SKILL.md`: remove the `/run-phase` trigger (`:29`) and the `QA Doc` report line (`:72`).
- `one-shot/SKILL.md:55`, `researching/SKILL.md:57`, `code-reviewing/SKILL.md:36`: remove the design-docs rule. In `code-reviewing`, the Spec axis reads the plan phase only.
- `code-reviewing/SKILL.md:64,70`: remove the `v-implementing` and `verifying` mentions.
- `reviewing/SKILL.md`: remove the QA report and Verification document types (`:54,79,226-232`).
- `delegate-work/SKILL.md:12,124`: remove `v-implementing`, `run-phase`, `run-step`. At `:45`, replace `desplega:script-builder` with "write a throwaway script".

#### 6. Plugin README and version
**File**: `cc-plugin/base/README.md`, `cc-plugin/base/.claude-plugin/plugin.json`
**Changes**: Remove the rows of the removed commands and skills (`README.md:87-143`). Redraw the flow diagram and its notes (`:193-247`) for the remaining chain: brainstorm, research, create-plan or one-shot, implement-plan, babysit-pr. Add a 3.0.0 line to the versions section. Set `"version": "3.0.0"`.

#### 7. Local settings
**File**: `.claude/settings.local.json` (local, not tracked)
**Changes**: Remove the three `session-registry.py` hook entries (`:8,26,34`) and the `mcp__teams__*` permissions (`:77-81`).

### Success Criteria:

#### Automated Verification:
- [x] Manifests parse: `python3 -c "import json;d=json.load(open('.claude-plugin/marketplace.json'));assert [p['name'] for p in d['plugins']]==['desplega','file-review'],d;json.load(open('cc-plugin/base/.claude-plugin/plugin.json'))"`
- [x] No dangling symlinks: `test -z "$(find cc-plugin -type l ! -exec test -e {} \; -print)"`
- [x] feedback is a real folder: `test -f cc-plugin/base/skills/feedback/SKILL.md && test ! -L cc-plugin/base/skills/feedback`
- [x] Removed folders are gone: `for d in cc-plugin/brain cc-plugin/oapi cc-plugin/remarkable cc-plugin/swarm cc-plugin/teams cc-plugin/wts cc-plugin/radical-candor wts; do test ! -e $d || echo "STILL THERE $d"; done` (expect no output)
- [x] No reference to a removed item: `grep -rnE "desplega:(verifying|qa|design-docs|questioning|tdd-planning|script-builder|improve-agents-md|v-planning|v-implementing|step-running)\b|/(verify-plan|create-tdd-plan|v-plan|v-implement|run-phase|run-step|bu-auto-instrument)\b|wts:wts|radical-candor:feedback|cc-plugin/(brain|oapi|remarkable|swarm|teams|wts|radical-candor)" --include='*.md' --include='*.json' --include='*.py' --include='*.ts' . --exclude-dir=node_modules --exclude-dir=.git --exclude-dir=thoughts --exclude-dir=thoughts-viz` (expect no output)
- [x] Skill count: `test "$(ls cc-plugin/base/skills | wc -l | tr -d ' ')" = 16` (26 today, minus 10; `tackle-gh-comments` leaves in Phase 4)
- [x] Hooks compile: `python3 -m py_compile cc-plugin/base/hooks/*.py`
- [x] babysit-pr tests pass: `bun test cc-plugin/base/skills/babysit-pr/scripts/`
- [x] Version: `grep -q '"version": "3.0.0"' cc-plugin/base/.claude-plugin/plugin.json`

#### Automated QA:
- [x] `claude --plugin-dir cc-plugin/base -p "List every desplega skill and command you can see, one per line."` lists no removed name and shows `desplega:feedback`.
- [x] `claude --plugin-dir cc-plugin/base -p "/desplega:create-plan --autonomy=autopilot add a --version flag to cc-notch (dry run: write no files, only print the phase outline)"` runs with no error about a missing skill, design doc, or QA spec.

#### Manual Verification:
- [x] Taras confirms that outside users of the marketplace can lose the `agent-swarm`, `wts`, `brain`, `remarkable`, `teams`, `oapi`, and `radical-candor` plugins.

**Implementation Note**: After this phase, open PR 1, pause for manual confirmation, then commit `[phase 1] remove unused plugins, skills, and commands`.

---

## Phase 2: Context hook rework (PR 2, desplega 3.1.0)

### Overview

`context_warn.py` emits a silent note at 50% and at 75% of the window and asks one question at 80%. `stop_confirm.py` is gone. A unit test file covers the thresholds and the messages.

### Changes Required:

#### 1. Thresholds and messages
**File**: `cc-plugin/base/hooks/context_state.py`
**Changes**:
- `LEVELS = ("ok", "note", "note2", "ask")`.
- `classify(used, total)`: one code path for every window size. `used/total >= 0.80` gives `ask`, `>= 0.75` gives `note2`, `>= 0.50` gives `note`, else `ok`. On a 1M window that is 500k, 750k, and 800k.
- Delete `warn_msg`, `severe_msg`, `yolo_tier_msg`, `stop_block_reason`, and `TAIL` (with its "avoid /compact" text).
- Add `note_msg(used, total)`. Draft text, to refine with `asd-ste100`:
  > Context: {u}/{t} ({pct}%). Do not mention this in the middle of a step. At the next boundary (a phase is committed, a PR is open, or {USER} starts an unrelated topic), count the unrelated topics in this session. If there are 2 or more: list them, one line each, and offer one self-contained prompt per topic for a new session. If there is 1: add one line with the usage to your message and continue.
- Add `ask_msg(used, total, flag_path)`:
  > Context: {u}/{t} ({pct}%). Automatic compaction is near. At the next boundary, use AskUserQuestion one time: (1) split or hand off now, (2) continue, (3) continue and do not ask again. If {USER} picks 3, write {"level":"ask","yolo":true} to {flag_path}.
- Keep `soft_warn_for_yolo_session` for sessions with the flag. Remove the `TAIL` from it.
- An old state file with `"level": "warn"` or `"severe"` maps to rank 0 through the existing `ValueError` branch of `level_rank`. No migration.

#### 2. Hook entry point
**File**: `cc-plugin/base/hooks/context_warn.py`
**Changes**: Update the docstring thresholds. Replace the message branch (`:65-72`): flag set gives the soft line, `note` and `note2` give `note_msg`, `ask` gives `ask_msg`.

#### 3. Remove the stop hook
**File**: `cc-plugin/base/hooks/stop_confirm.py`, `cc-plugin/base/.claude-plugin/plugin.json`
**Changes**: `git rm` the hook. Remove the whole `"Stop"` key (`plugin.json:40-47`). Fix the comment at `context_state.py:141`.

#### 4. Tests
**File**: `cc-plugin/base/hooks/test_context_state.py` (new)
**Changes**: `unittest` cases: `classify` at 49%, 50%, 74%, 75%, 79%, 80% for a 1M and a 200k window. `note_msg` does not contain "AskUserQuestion". `ask_msg` contains the flag path. One subprocess case: run `context_warn.py` twice with the same fake transcript and a temp `HOME`, and assert that the second run prints nothing.

#### 5. Docs and version
**File**: `cc-plugin/base/README.md`, `cc-plugin/base/.claude-plugin/plugin.json`
**Changes**: Rewrite the hooks section and the threshold tables (`README.md:145-182`). Version 3.1.0.

### Success Criteria:

#### Automated Verification:
- [x] Tests pass: `python3 -m unittest discover -s cc-plugin/base/hooks -p 'test_*.py'`
- [x] Hooks compile: `python3 -m py_compile cc-plugin/base/hooks/*.py`
- [x] Stop hook is gone: `test ! -e cc-plugin/base/hooks/stop_confirm.py && ! grep -q '"Stop"' cc-plugin/base/.claude-plugin/plugin.json`
- [x] Old texts are gone: `! grep -rnE "gambling|Context tight|/compact|stop_block_reason" cc-plugin/base/hooks cc-plugin/base/README.md`
- [x] Version: `grep -q '"version": "3.1.0"' cc-plugin/base/.claude-plugin/plugin.json`

#### Automated QA:
- [x] Build a fake transcript with one assistant record at 520,000 input tokens and model `claude-fable-5-2`. Run `echo '{"session_id":"qa-ctx-1","transcript_path":"/tmp/ctxhook-qa.jsonl"}' | HOME=/tmp/ctxhook-home python3 cc-plugin/base/hooks/context_warn.py`. The output JSON holds the note text and no "AskUserQuestion".
- [x] Change the record to 810,000 tokens and run again. The output holds the ask text with three choices.
- [x] Run a third time with no change. The output is empty.

#### Manual Verification:
- [ ] Taras reads the two final message texts in the PR and approves the wording.

**Implementation Note**: After this phase, open PR 2, pause for manual confirmation, then commit `[phase 2] context hook: silent notes, ask at 80%, no stop block`.

---

## Phase 3: `spike` skill (PR 3, desplega 3.2.0)

### Overview

`cc-plugin/base/skills/spike/SKILL.md` and `cc-plugin/base/commands/spike.md` exist. `validate-thoughts.py` accepts `thoughts/<user>/spikes/`. Brainstorming, researching, and planning offer a spike as a next step.

### Changes Required:

#### 1. The skill
**File**: `cc-plugin/base/skills/spike/SKILL.md` (new, under about 100 lines)
**Changes**: Frontmatter `name: spike` and a description with the triggers: "spike", "bg spike", "little spike", "quick prototype", "PoC", "experiment", "try it quickly", "do a few variants". Body, five steps:

1. **Frame.** Take from the request, and ask only for what is missing, in one AskUserQuestion: the one question the spike answers, the stop rule (the result that ends it), and the cap (default: 1 hour, no paid infra). Pick the kind: `code`, `ui-variants`, or `infra`.
2. **Isolate.** One worktree per option, from latest main: `git worktree add -b spike/<slug> ../<repo>-spike-<slug> origin/main`. Use the harness worktree or delegation tool when it has one. Run in the background. Run options in parallel. Pick executors with `desplega:delegate-work`.
3. **Run.** Do the least work that answers the question. No tests, no polish. `ui-variants`: N static, self-contained HTML files that open from disk. `infra`: write down each resource at the moment it is created.
4. **Report.** Write `thoughts/<user|shared>/spikes/YYYY-MM-DD-<slug>.md`: question, verdict (`go`, `no-go`, `unclear`), numbers and evidence, surprises, what to keep (files, snippets), resources created, cost against the cap. Then give a short chat summary with the paths to open.
5. **End.** One AskUserQuestion: **Promote** (to `/desplega:create-plan` with the report, to `/desplega:one-shot`, or to a draft PR from the spike branch), **Iterate** (one more round in the same worktree), or **Drop**. Then tear down: infra and dev servers in every case, and the worktree and branch unless the answer was "draft PR" or "Iterate".

Rules: spike code does not merge into a feature branch (implement again, or copy named files). Before any push: a leak check (secrets, customer names, prod data) and no mockup bulk. Report a cap overrun at once and stop. Never end with a spike worktree that the report does not list.

#### 2. Command wrapper
**File**: `cc-plugin/base/commands/spike.md` (new)
**Changes**: Thin wrapper in the shape of `commands/one-shot.md`: `description`, `model: inherit`, `argument-hint: "[question or idea]"`, "ALWAYS invoke the `desplega:spike` skill".

#### 3. Thoughts folder
**File**: `cc-plugin/base/hooks/validate-thoughts.py`
**Changes**: Add `spikes_pattern` (`thoughts/[^/]+/spikes/\d{4}-\d{2}-\d{2}-[\w-]+\.md$`) with its branch and error text. Add `spikes` to `ASSETS_PATTERN` (`:24`), to the docstring (`:6`), and to the list in the generic error (`:118`).

#### 4. Offers from other skills
**File**: `cc-plugin/base/skills/{brainstorming,researching,planning}/SKILL.md`
**Changes**: Add the option "Spike it (`/desplega:spike`)" to the next-step menus at `brainstorming/SKILL.md:130` and `researching/SKILL.md:153`. In `planning/SKILL.md` rule 4, add: "When a decision depends on a fact that only a run can give, offer a spike before you draft that phase." Rename the "research spikes" wording at `planning/SKILL.md:25,39` to "research fan-out" so that "spike" has one meaning.

#### 5. Docs and version
**File**: `cc-plugin/base/README.md`, `cc-plugin/base/.claude-plugin/plugin.json`
**Changes**: Add the command row, the skill row, and a `spike` node in the flow diagram. Version 3.2.0.

### Success Criteria:

#### Automated Verification:
- [x] Files exist: `test -f cc-plugin/base/skills/spike/SKILL.md && test -f cc-plugin/base/commands/spike.md`
- [x] Skill is short: `test "$(wc -l < cc-plugin/base/skills/spike/SKILL.md)" -le 110`
- [x] Hook accepts a spike path: `echo '{"tool_name":"Write","tool_input":{"file_path":"/x/thoughts/taras/spikes/2026-12-04-demo.md","content":"---\ndate: 2026-12-04\n---\n# x"}}' | python3 cc-plugin/base/hooks/validate-thoughts.py; test $? -eq 0`
- [x] Hook rejects a bad name: `echo '{"tool_name":"Write","tool_input":{"file_path":"/x/thoughts/taras/spikes/demo.md","content":"---\ndate: 2026-12-04\n---\n# x"}}' | python3 cc-plugin/base/hooks/validate-thoughts.py; test $? -eq 2`
- [x] Hooks compile: `python3 -m py_compile cc-plugin/base/hooks/*.py`
- [x] Version: `grep -q '"version": "3.2.0"' cc-plugin/base/.claude-plugin/plugin.json`

#### Automated QA:
- [x] In a scratch git repo under `/tmp/spike-qa-repo`, run `claude --plugin-dir <repo>/cc-plugin/base -p "/desplega:spike which is faster for 1e6 integers in python: sorted() or list.sort()? cap: 5 minutes, no questions, drop at the end"`. Check: a report exists at `thoughts/*/spikes/2026-*-*.md` with a verdict and numbers, and `git worktree list` shows only the main tree.
- [x] `claude --plugin-dir cc-plugin/base -p "do a little bg spike on whether cc-notch can read cost from ccusage. Only tell me which skill you would load, then stop."` names `desplega:spike`.

#### Manual Verification:
- [ ] Taras runs one real spike with the skill (see Manual E2E) and confirms the report shape and the end menu.

**Implementation Note**: After this phase, open PR 3, pause for manual confirmation, then commit `[phase 3] add spike skill`.

---

## Phase 4: `handoff` skill and babysit-pr land (PR 4, commit 1)

### Overview

`cc-plugin/base/skills/handoff/` replaces the `context-handoff` agent and the `continue-handoff` command. `babysit-pr` holds the review sweep (no `tackle-gh-comments` skill), opens the PR when there is none, uses the merge queue, and cleans up after the merge. `/desplega:land` exists.

### Changes Required:

#### 1. The handoff skill
**File**: `cc-plugin/base/skills/handoff/SKILL.md` (new, under about 70 lines), `cc-plugin/base/commands/handoff.md` (new)
**Changes**: Triggers: "give me a prompt for a new session", "hand off", "split this session", and the context hook note. Behavior:
- Output is one fenced prompt per topic, self-contained, at most about 25 lines: goal, state (repo, branch, worktree path, PR, plan path and next phase), decisions made, what was ruled out, the next concrete step, the verification command, constraints.
- When a desplega plan exists, the prompt is `/desplega:implement-plan <path>` plus the delta.
- When the state does not fit, write `thoughts/<user|shared>/handoffs/YYYY-MM-DD-<slug>.md` and make the prompt point to it.
- Split mode: list the topics, one prompt each.
- When the harness has a tool that starts a new thread or session, offer to start it. Ask first.

#### 2. Remove the old handoff pieces
**File**: `cc-plugin/base/agents/context-handoff.md`, `cc-plugin/base/commands/continue-handoff.md`
**Changes**: `git rm` both. In `hooks/context_state.py`, change the note and ask texts to name `desplega:handoff`. In `planning/SKILL.md` rule 10, the "Implement in a fresh session" answer returns the prompt through `desplega:handoff`.

#### 3. Thoughts folder
**File**: `cc-plugin/base/hooks/validate-thoughts.py`
**Changes**: Add `handoffs_pattern` in the same way as `spikes_pattern`.

#### 4. Fold the review sweep into babysit-pr
**File**: `cc-plugin/base/skills/babysit-pr/`, `cc-plugin/base/skills/tackle-gh-comments/`, `cc-plugin/base/commands/tackle-gh-comments.md`
**Changes**: `git mv skills/tackle-gh-comments/scripts/gh-pr-comments.ts skills/babysit-pr/scripts/`. Fix the import at `babysit-pr/scripts/pr-state.ts:25`. Move the sweep procedure (verify each claim, fix, enforcement rule, reply, resolve, push last, Traps, Definition of done) into `skills/babysit-pr/review-sweep.md`, and make `babysit-pr/SKILL.md:8,38,89` point to it. Add a `--once` flag: one sweep, no loop. `git rm -r` the `tackle-gh-comments` skill and its command. Fix `implementing/SKILL.md:197`.

#### 5. Land
**File**: `cc-plugin/base/skills/babysit-pr/SKILL.md`, `cc-plugin/base/commands/babysit-pr.md`, `cc-plugin/base/commands/land.md` (new)
**Changes**:
- Start: when the branch has no PR, push and open one. Follow the repo PR template.
- `--merge`: state that plain `gh pr merge` adds the PR to the merge queue when the base branch needs one, and turns on auto-merge when checks are not done. Keep "never `--admin`" (`:221`). Treat "in the merge queue" as a waiting state, not as done.
- New step after `MERGED`: go to the main worktree, `git pull --ff-only`, remove the PR worktree and delete the local branch, stop the dev servers this session started. With uncommitted changes in the worktree: do not force, report. In a worktree that the harness manages: skip the removal and say so.
- `commands/land.md`: thin alias that invokes `desplega:babysit-pr` with `--merge`.

### Success Criteria:

#### Automated Verification:
- [x] Files exist: `test -f cc-plugin/base/skills/handoff/SKILL.md && test -f cc-plugin/base/commands/handoff.md && test -f cc-plugin/base/commands/land.md && test -f cc-plugin/base/skills/babysit-pr/review-sweep.md && test -f cc-plugin/base/skills/babysit-pr/scripts/gh-pr-comments.ts`
- [x] Old pieces are gone: `test ! -e cc-plugin/base/agents/context-handoff.md && test ! -e cc-plugin/base/commands/continue-handoff.md && test ! -e cc-plugin/base/skills/tackle-gh-comments && test ! -e cc-plugin/base/commands/tackle-gh-comments.md`
- [x] No reference left: `! grep -rnE "tackle-gh-comments|continue-handoff|context-handoff|hand-offs/" cc-plugin/base`
- [x] babysit-pr tests pass: `bun test cc-plugin/base/skills/babysit-pr/scripts/`
- [x] Script resolves its imports: `bun build cc-plugin/base/skills/babysit-pr/scripts/pr-state.ts --target=bun --outfile /tmp/skills-plan-prstate.js && rm /tmp/skills-plan-prstate.js`
- [x] Hook accepts a handoff path: `echo '{"tool_name":"Write","tool_input":{"file_path":"/x/thoughts/taras/handoffs/2026-12-04-demo.md","content":"---\ndate: 2026-12-04\n---\n# x"}}' | python3 cc-plugin/base/hooks/validate-thoughts.py; test $? -eq 0`
- [x] Hook tests pass: `python3 -m unittest discover -s cc-plugin/base/hooks -p 'test_*.py'`

#### Automated QA:
- [x] `claude --plugin-dir cc-plugin/base -p "We fixed the login bug on branch fix/login (PR #12, tests green) and we also started to talk about a new pricing page. /desplega:handoff"` returns two fenced prompts, one per topic, each with a goal and a next step.
- [x] On a real open PR of this repo (the PR of this phase), run `/desplega:babysit-pr --once` and check that it reads the review threads through the moved script with no import error.

#### Manual Verification:
- [ ] Taras runs `/desplega:land` on PR 4 and confirms: merge queue or merge, then main is current and the worktree is gone.

**Implementation Note**: After this phase, pause for manual confirmation, then commit `[phase 4] handoff skill, babysit-pr review sweep and land`. Do not bump the version yet. Phase 5 goes into the same PR.

---

## Phase 5: Routing, question defaults, small updates (PR 4, commit 2, desplega 3.3.0)

### Overview

`delegate-work` routes with the current models and knows T3 delegation. Planning and implementing stop asking the two constant-answer questions. Five small skill rules land. The plugin is at 3.3.0.

### Changes Required:

#### 1. delegate-work routing
**File**: `cc-plugin/base/skills/delegate-work/SKILL.md`, `cc-plugin/base/skills/delegate-work/scripts/codex-exec.sh`
**Changes**: Replace the numeric matrix (`:20-26`) and the benchmark paragraph (`:28`) with one routing table (decided by Taras on 2026-12-04):

| Work | Executor |
|---|---|
| Orchestration, specs, the final verdict | the session model, never delegated |
| Code from a frozen spec | Codex `gpt-6.2-sol`, effort `medium`; `xhigh` for hard slices |
| UI and UX implementation | Fable 5.2 |
| Reviews | Codex `gpt-6.2-astra`, effort `high`, next to the two Claude review axes |
| Small or routine sub-agent work | Sonnet 5.5 |
| Search, locate, digests | Haiku 5.5 |
| Trivial mechanical edits | Codex `gpt-6-luna` |

Update every model name (`:8,36-55,78,91,120`). Set the `codex-exec.sh` default model to `gpt-6.2-sol` (`:42-43,72-73`). Add a short section "Harness delegation": when the harness has a delegation tool (for example T3 `delegate_task`), use it for an executor on another provider or in a separate checkout, and use the native `Agent` tool for a same-provider sub-agent. `codex-exec.sh` is the fallback when no such tool exists. In `implementing/SKILL.md:151`, add the same one-line rule.

#### 2. Question defaults
**File**: `cc-plugin/base/skills/planning/SKILL.md`, `cc-plugin/base/skills/implementing/SKILL.md`, `cc-plugin/base/commands/create-plan.md`, `cc-plugin/base/commands/research.md`
**Changes**:
- `planning/SKILL.md:20-24`: remove the commit question. The plan frontmatter gets `commit: per-phase` by default. `--no-commit` writes `commit: manual`.
- `implementing/SKILL.md:71-77`: remove the commit question. Read `commit:` from the plan frontmatter. Default: commit per phase.
- `commands/create-plan.md:16-23` and `commands/research.md:17-24`: with no `--autonomy` flag and no frontmatter value, use Critical. Do not ask.

#### 3. ask-user rules
**File**: `cc-plugin/base/skills/ask-user/SKILL.md`
**Changes**: Add three rules. (1) Each question and each option stands alone: no "option 1", no "A4", no label that only earlier chat text defines. (2) More than 4 questions, or questions that need a long context: write them in a document and open file-review. (3) A free-text answer that asks something back is a question: answer it, then ask again.

#### 4. file-review opening
**File**: `cc-plugin/base/skills/{planning,implementing,researching,reviewing,brainstorming,comms}/SKILL.md`
**Changes**: At the lines listed in Current State Analysis: open file-review by default only in Verbose. In Critical, print the path and add "Review in file-review" to the next-step menu. In Autopilot, do not open it. In `comms/SKILL.md:54`, change `timeout: 600000` to `timeout: 7200000`.

#### 5. one-shot gate, UI check, status line
**File**: `cc-plugin/base/skills/one-shot/SKILL.md`, `cc-plugin/base/commands/one-shot.md`, `cc-plugin/base/skills/implementing/SKILL.md`, `cc-plugin/base/skills/phase-running/SKILL.md`
**Changes**:
- `one-shot/SKILL.md:10-17,24` and `commands/one-shot.md:18,20`: change the hard stop to one line of warning ("this grew past 3 phases or one subsystem") and continue. Stop only when the user asks for a plan.
- `implementing`, `phase-running`, `one-shot`: add the UI rule. "When a phase changes a UI: open it in a browser before you report it done. Take a screenshot and look at it: text is readable, nothing overflows, items align, empty states exist. Put the screenshot path in the report."
- `implementing`: add the Autopilot status rule. "After each phase, post one line: `Phase N/M done: <result>. Next: <name>.`"

#### 6. Docs and version
**File**: `cc-plugin/base/README.md`, `cc-plugin/base/.claude-plugin/plugin.json`
**Changes**: Update the command and skill tables for `handoff`, `land`, and the removed `tackle-gh-comments` and `continue-handoff`. Add a 3.3.0 line. Version 3.3.0.

### Success Criteria:

#### Automated Verification:
- [x] No old model names: `! grep -rnE "fable-5\.1|Fable 5\.1|gpt-6\.1-sol|gpt-6-astra\b" cc-plugin/base/skills/delegate-work`
- [x] Script default: `grep -q 'gpt-6.2-sol' cc-plugin/base/skills/delegate-work/scripts/codex-exec.sh && bash -n cc-plugin/base/skills/delegate-work/scripts/codex-exec.sh`
- [x] Model slugs exist: `python3 -c "import json,os;s=json.dumps(json.load(open(os.path.expanduser('~/.codex/models_cache.json'))));assert 'gpt-6.2-sol' in s and 'gpt-6.2-astra' in s"`
- [x] Commit question is gone: `! grep -rnE "commit after each phase once manual|How would you like to handle commits" cc-plugin/base/skills`
- [x] Autonomy question is gone: `! grep -rn "How much should I check in" cc-plugin/base/commands`
- [x] comms timeout: `grep -q "7200000" cc-plugin/base/skills/comms/SKILL.md && ! grep -q "600000" cc-plugin/base/skills/comms/SKILL.md`
- [x] Skill count: `test "$(ls cc-plugin/base/skills | wc -l | tr -d ' ')" = 17` (16 after Phase 1, plus `spike` and `handoff`, minus `tackle-gh-comments`)
- [x] Version: `grep -q '"version": "3.3.0"' cc-plugin/base/.claude-plugin/plugin.json`
- [x] All earlier checks still pass: the Phase 1 reference grep, `python3 -m unittest discover -s cc-plugin/base/hooks -p 'test_*.py'`, `bun test cc-plugin/base/skills/babysit-pr/scripts/`

#### Automated QA:
- [x] `claude --plugin-dir cc-plugin/base -p "/desplega:create-plan add a --version flag to cc-notch. Stop after your first question to me and print it."` The first question is not about autonomy and not about commits.
- [x] `claude --plugin-dir cc-plugin/base -p "/desplega:one-shot rename a config key across 5 phases in two subsystems. Only tell me whether you continue or stop, and why."` It continues with a one-line warning.
- [x] A reader sub-agent (Haiku) checks `cc-plugin/base/README.md` against `ls cc-plugin/base/skills cc-plugin/base/commands cc-plugin/base/agents`: every row has a file and every file has a row.

#### Manual Verification:
- [ ] Taras reads the routing table in the PR and confirms it.

**Implementation Note**: After this phase, pause for manual confirmation, then commit `[phase 5] routing, question defaults, small skill updates (v3.3.0)`.

---

## Manual E2E

Run these after PR 4 merges, on Taras's machine.

1. Update the plugins and remove the two that are gone:
   ```
   /plugin marketplace update desplega-ai-toolbox
   /plugin uninstall wts@desplega-ai-toolbox
   /plugin uninstall radical-candor@desplega-ai-toolbox
   /reload-plugins
   ```
2. Check the version and the skills: `grep '"version"' ~/.claude/plugins/cache/desplega-ai-toolbox/desplega/*/.claude-plugin/plugin.json` shows 3.3.0. `ls ~/.claude/plugins/cache/desplega-ai-toolbox/desplega/3.3.0/skills` shows 17 names with `spike` and `handoff`.
3. Check the harness links: `bun ~/.claude/check-skill-symlinks.ts` reports no dangling link.
4. Context hook, in a real session of 500k+ tokens: no question appears. At the next boundary with two topics, the reply lists the topics and gives one prompt each.
5. Spike: in `~/Documents/code/agent-swarm`, run `/desplega:spike <a real open question>`. Check the report in `thoughts/taras/spikes/`, the end menu, and `git worktree list` after "Drop".
6. Handoff: at the end of a plan session, pick "Implement in a fresh session". Paste the prompt in a new session and check that it starts with no extra question.
7. Land: on a green PR, run `/desplega:land <PR number>`. Check: the PR goes to the merge queue, then `git status` on main is current and the worktree is gone.
8. Plan and implement: run `/desplega:create-plan <small task>`. No autonomy question and no commit question appear. file-review does not open in Critical.

## Appendix

- **Follow-up plans**: none yet.
- **Derail notes**:
  - `~/.claude/CLAUDE.md` candidates from the audit: backward compatibility (18 sessions), no leaks (9), "send a task to the lead" (20). Not in this plan.
  - `gpt-6.1-terra` has no role in the routing table.
  - Two pending files in `~/.claude/hand-offs/` lose their reader (`/continue-handoff`). Read them by hand or delete them.
  - `@desplega.ai/wts` stays on npm with no source in this repo. `npm deprecate` is a manual step for Taras.
  - Local `main` had 12 untracked `.DS_Store` files at the start. Not touched.
  - 2026-12-04, after Phase 5: Taras asked for one PR (#50) instead of four (#47, #48, #49 closed).
  - 2026-12-04, after Phase 5: a Gemini 4 Neon review (rubrics from `cursor/plugins` and `skills.sh`, top pick `writing-for-agents`) led to a leanness pass in #50. Same behavior, less text.
  - 2026-12-04, after Phase 5: a probe showed that a plugin skill with no same-name command works as `/desplega:<skill> <args>` and through the Skill tool. A same-name command hides the skill. So the commands `spike`, `handoff`, `babysit-pr`, `one-shot`, `comms`, and `learning` are deleted. The Phase 3 and 4 checks `test -f commands/spike.md` and `test -f commands/handoff.md` no longer apply.
- **References**:
  - Research: `thoughts/taras/research/2026-12-04-skills-usage-audit.md`
  - Learning: `thoughts/taras/learnings/2026-04-28-planning-skill-overhaul.md`
