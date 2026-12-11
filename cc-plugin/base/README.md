# Agentic Coding 101 with Claude Code

> A Claude Code plugin marketplace to help you start applying effective agentic coding patterns in your projects.

## Motivation

Agentic coding with Claude Code might seem "trivial" at first, as by just writing a prompt it seems that it all "just works". But in reality is not that simple... let me try to explain why.

### Problem 1: Writing Prompts

Writing good prompts is hard, but it's the first step to get good results, specially at scale or in non-greenfield projects. What you pass to the LLM matters a lot as it will steer the conversation, it's has a butterfly effect.

The set of plugins offered here aim to help reducing the effect of a bad prompt, by providing ways to iterate, breakdown and reduce the compounding effect of a bad prompt by splitting the development process in smaller steps.

### Problem 2: Context management

On the other hand, leaving CC running for long periods of times yield to high context usage, unwanted compactifications and overall needle in a haystack situations. For that, the process mentioned above in which we break down the development in smaller steps helps a lot to control that.

In practice, results get worse as the context fills up (see the DEX videos below). The context hook of this plugin gives notes at 50% and 75% of the window, and asks one question at 80%.

Here's an [article that I wrote regarding context engineering](https://www.tarasyarema.com/blog/agent-context-engineering).

### Problem 3: Human in the loop

Finally, some of the keys of the proposed agentic coding patterns described in these plugins are to forcefully insert human in the loop at key points of the development process. 

This is important, as some of the patterns described here go "against" one-shotting your solutions, but rather do an iterative "gradient descent" approach to get to the desired solution.

## How does it work?

### Installation

From inside Claude Code, run:

```bash
/plugin marketplace add desplega-ai/ai-toolbox
```

or from the terminal

```bash
claude plugin marketplace add desplega-ai/ai-toolbox
```

Then install the plugin inside it with:

```bash
/plugin install desplega@desplega-ai-toolbox
```

### Versions

By default, `marketplace add` tracks `main` and auto-updates. To pin to a specific release, append `@<tag>`:

```bash
/plugin marketplace add desplega-ai/ai-toolbox@cc-desplega-1.13.0
```

Tag scheme: `cc-desplega-<semver>`. Current pinnable tags:

| Tag | Notes |
|-----|-------|
| `cc-desplega-2.0.0` | Latest tag. Shape D planning, three Success Criteria buckets, v-skills (DAG plans), step-running (the last two removed in 3.0.0). |
| `cc-desplega-1.13.0` | Last 1.x release. Pin here if you want pre-v2 behavior. |

Current version on `main` is `3.3.0`.

**v3.3.0**: New `handoff` skill: one prompt per topic for a new session. It replaces the old handoff agent and its continue command. `babysit-pr` now holds the review sweep and has `--once`. The separate PR-comments skill and command are removed. `babysit-pr` also opens a missing PR and cleans up after the merge. New `/land` command (`babysit-pr --merge`). `delegate-work` routes to Codex `gpt-6.2-sol`, `gpt-6.2-astra`, and Fable 5.2, and uses a harness delegation tool when one exists. `create-plan` and `research` do not ask for the autonomy mode (default Critical). `planning` and `implementing` do not ask about commits (plan frontmatter `commit:`, default `per-phase`). file-review opens by default only in Verbose. `one-shot` warns and continues past its scope. The commands `spike`, `handoff`, `babysit-pr`, `one-shot`, `comms`, and `learning` are removed: their skills run directly as `/desplega:<skill>`. `/land` invokes the `babysit-pr` skill with `--merge`. The command files, hooks, and PR skills are shorter. `spike` copies the Keep files to `spikes/assets/` only when it removes the spike worktree.

**v3.2.0**: New `spike` skill and `/spike` command. A spike answers one question in an isolated worktree, writes a report to `thoughts/<user>/spikes/`, and ends with promote, iterate, or drop. Brainstorming, research, and planning offer a spike as a next step.

**v3.1.0**: The context hook gives silent notes at 50% and 75% of the window and asks one question at 80%. The same thresholds apply to every window size. The `Stop` hook (`stop_confirm.py`) is removed. The hook never blocks a stop.

**v3.0 breaking changes** (pin to `cc-desplega-2.0.0` if you still need a removed skill or command):

- Removed skills: `tdd-planning`, `verifying`, `script-builder`, `design-docs`, `qa`, `questioning`, `improve-agents-md`, `v-planning`, `v-implementing`, `step-running`.
- Removed commands: `create-tdd-plan`, `verify-plan`, `script-builder`, `qa`, `question`, `improve-agents-md`, `v-plan`, `v-implement`, `commit`, `run-phase`, `bu-auto-instrument`.
- The `feedback` skill now lives in this plugin. The marketplace no longer offers the `agent-swarm`, `wts`, `brain`, `remarkable`, `teams`, `oapi`, and `radical-candor` plugins.
- Plans have no `### QA Spec (optional):` block. `implementing` ends with one end-to-end evidence run instead of a `verify-plan` offer.

**v2.0 breaking changes** (released — pin to `cc-desplega-1.13.0` if your workflow depends on v1 contracts):

- `planning` skill restructured around "Setup + 10 Rules" (Shape D); old "Process Steps" headings are gone.
- Plan templates use three Success Criteria buckets: **Automated Verification** + **Automated QA** + **Manual Verification** (was two).
- `### QA Spec (optional):` block now links to an external QA doc (`qa` skill, removed in 3.0.0). Inline test scenarios moved out.
- New `desplega:ask-user` skill consolidates `AskUserQuestion` conventions; other skills point at it instead of duplicating boilerplate.
- File-review is always-on by default (was a per-run preference question).
- New skills: `v-planning` / `v-implementing` (DAG plans for parallel execution) + `step-running` (atomic step sub-agent).
- Consumer-skill API changes: `phase-running` reports three buckets; `implementing` handles `QA Doc: <path>` by invoking the `qa` skill (removed in 3.0.0).

### What's inside?

Inside you will find:

- [commands](./commands) - Entrypoint commands for the workflow stages
- [agents](./agents) - Sub-agents to be used by the commands
- [skills](./skills)
- [hooks](./hooks) - Lifecycle hooks (context-window pressure warnings, `thoughts/` validation, plan-checkbox tracking)

#### Commands

A command is an entry point with its own flags. Each command invokes one skill.

| Command | Description |
|---------|-------------|
| `research` | Document codebase as-is with thoughts directory (`researching` skill) |
| `create-plan` | Create detailed implementation plans through research and iteration (`planning` skill) |
| `implement-plan` | Execute approved plans phase by phase (`implementing` skill) |
| `brainstorm` | Interactive Socratic Q&A exploration of ideas (`brainstorming` skill) |
| `review` | Structured critique of research, plan, and brainstorm documents (`reviewing` skill) |
| `land` | `babysit-pr --merge`: merge (or join the merge queue), then clean up the worktree and branch |

#### Skills

Invoke a skill as `/desplega:<skill> [arguments]`, for example `/desplega:spike can X read Y?` or `/desplega:babysit-pr 1044 --once`. Claude also invokes a skill when the request matches its description.

| Skill | Description |
|-------|-------------|
| `researching` | Codebase research: direct reads for a narrow question, parallel sub-agents for a broad one |
| `planning` | Interactive plan creation with research and iteration |
| `implementing` | Phase-by-phase plan execution with verification |
| `delegate-work` | Executor routing policy: picks the model (Claude tier or Codex variant) for every delegated task, with worktree/exec mechanics via `codex-exec.sh` |
| `brainstorming` | Socratic Q&A exploration producing pre-PRD documents |
| `one-shot` | Small-scope plan+implement in one session, tracked in a `plans-yolo/` file. Past ~3 phases or one subsystem it warns in one line and continues |
| `spike` | Time-boxed experiment in an isolated worktree: a `spikes/` report with a verdict, then promote, iterate, or drop |
| `reviewing` | Structured critique with severity categorization |
| `phase-running` | Atomic phase execution as background sub-agent |
| `learning` | Compounding knowledge via tiered backends (local/qmd/agent-fs) |
| `engineering-standards` | The senior-engineer simplicity bar: named tests (deletion, two-adapters, …), smell table, `runbooks/` convention, Pushback protocol |
| `code-reviewing` | Two-axis diff review (Standards vs Spec), reported separately: inline for a small diff, fresh parallel sub-agents for a large or risky one |
| `babysit-pr` | Round loop on a PR: open it if needed, fix CI, run the review sweep (`review-sweep.md`), rebase, re-trigger discovered reviewers, wait in the background, stop when clean on head. `--once` runs one round. `--merge` merges and cleans up |
| `handoff` | One self-contained prompt per topic for a new session. Long state goes to `thoughts/<user>/handoffs/` |
| `feedback` | Radically Candid feedback, based on Kim Scott's framework |
| `ask-user` | Shared conventions for `AskUserQuestion` prompts across the other skills |
| `comms` | Four re-expression modes: Simpler (casual re-explain), Visual (diagram / code-shape sketch / HTML), Joint, Precise (ASD-STE100 rewrite) |

#### Agents

| Agent | Description |
|-------|-------------|
| `codebase-locator` | Finds the files and folders for a feature or task |
| `codebase-analyzer` | Explains how a specific component works, with `file:line` references |
| `codebase-pattern-finder` | Finds similar implementations and usage examples to copy from |
| `web-search-researcher` | Searches the web for current information |
| `phase-running` | Runs one plan phase as a background sub-agent (uses the `phase-running` skill) |

#### Hooks

The plugin also registers a few lifecycle hooks (see [`hooks/`](./hooks) and the `hooks` block in [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json)):

- **Context-window pressure notes** (`context_warn.py` on `UserPromptSubmit`). This is the enforcement arm of "Problem 2" above. At 50% and 75% of the window, the hook gives Claude a silent note. Claude does not interrupt the current step. At the next boundary (a commit, an open PR, or a new unrelated topic), Claude counts the unrelated topics in the session. With 2 or more topics, Claude lists them and gives one prompt per topic for a new session (`desplega:handoff`). With 1 topic, Claude adds one usage line and continues. At 80%, Claude asks you one question at the next boundary: move to a new session, continue, or continue and do not ask again. The hook never blocks a stop.
- **`thoughts/` validation** (`validate-thoughts.py` on `Write|Edit`): keeps thoughts-directory writes well-formed.
- **Plan checkbox tracking** (`plan_checkbox_*.py`): keeps plan progress in sync during `implement`.

**Window detection.** The warnings scale to the model's real context window. Large-window models (Opus 4.6+, Sonnet 4.x, every 5.x family including Haiku 5.5) are treated as **1M**. Haiku 4.x, Opus 4.5 and older, and non-Claude models as **200k**. Claude Code strips the `[1m]` variant from everything it writes to disk, so detection layers model family + env signals + observed peak usage (>200k proves a 1M window). See the comments in [`hooks/context_state.py`](./hooks/context_state.py).

**Thresholds.** One rule applies to every window size. Each level fires **once per upward crossing** (throttled per session).

| Level | % of window | Tokens on 1M | Tokens on 200k | What the hook does |
|-------|-------------|--------------|----------------|--------------------|
| `ok` | < 50% | 0 to 500k | 0 to 100k | silent |
| `note` | 50 to 75% | 500k to 750k | 100k to 150k | silent note: at the next boundary, count the unrelated topics. With 2 or more, give one prompt per topic for a new session |
| `note2` | 75 to 80% | 750k to 800k | 150k to 160k | the same note again |
| `ask` | >= 80% | 800k+ | 160k+ | one `AskUserQuestion` at the next boundary: move to a new session / continue / continue and do not ask again |

If you pick "continue and do not ask again", Claude writes a `yolo` flag to the session state file. After that, the hook shows only a one-line usage note.

#### Workflow

The complete workflow chain:

```mermaid
flowchart LR
    B[brainstorm]:::stage
    R[research]:::stage
    P[create-plan]:::stage
    OS["one-shot<br/><i>small scope</i>"]:::stage
    SP["spike<br/><i>one question</i>"]:::aux
    I[implement-plan]:::stage
    PR[phase-running]:::aux
    BP[babysit-pr]:::stage
    L[learning]:::aux
    RV[review]:::aux

    B -.->|clear context| R
    R -.->|clear context| P
    P -.->|clear context| I

    B --> R
    R --> P
    R --> OS
    P --> I
    I --> PR --> I
    I --> BP
    OS --> BP

    P -.->|downscope| OS
    OS -.->|escalate| P
    RV -.->|critique| P
    B --> SP
    R --> SP
    P -.->|open fact| SP
    SP -.->|promote| P
    SP -.->|promote| OS

    classDef stage fill:#1f6feb,stroke:#0b3a8f,color:#fff,font-weight:bold;
    classDef aux fill:#eef2f7,stroke:#6b7280,color:#111;
```

**Context control (the dotted "clear context" arrows):** after each major stage (`brainstorm`, `research`, `plan`, `implement`), start a **new Claude Code session** before the next one. The `thoughts/` file of each stage is the handoff, so every stage writes to disk. Results get worse as the context fills up (see "Problem 2" above). Clearing between stages is a load-bearing part of the workflow, not an optimization. Use `/desplega:handoff` to get one prompt per topic for the new session.

**Variants and helpers:**
- `one-shot` collapses the plan, implement, and review steps into one session for small tasks (about 3 phases or fewer, one subsystem). It tracks the work in a small `plans-yolo/` file. When the scope grows past that, it writes a one-line warning and continues. It hands off to `create-plan` only when you ask for a plan.
- `spike` answers one question with the least work, in an isolated worktree. It writes a `spikes/` report with a verdict. Then it promotes the result to `create-plan` or `one-shot`, runs one more round, or drops it.
- `implement-plan` runs each phase in a `phase-running` sub-agent and ends with one end-to-end evidence run.
- `babysit-pr` takes the PR from `implement-plan` or `one-shot` and keeps it moving until it is clean on its head commit.
- `delegate-work` layers on top of `implement-plan` and ad-hoc sub-agent spawning. The orchestration stays the same, but each phase or task goes to the cheapest executor (Claude tier or Codex variant) that clears the quality bar.
- `learning` is out-of-band. Capture reusable knowledge when you notice a pattern worth keeping across runs.
- `review` can run at any stage to critique a document before you move on.

## Inspiration

Highly inspired on [Humanlayer](https://www.humanlayer.dev/) and it's github repository [`humanlayer/humanlayer`](https://github.com/humanlayer/humanlayer). Highly recommend checking it out!

Also, some of the videos from DEX, here are some good ones to start with:

- [Advanced Context Engineering for Agents](https://www.youtube.com/watch?v=IS_y40zY-hc)
- [12-Factor Agents: Patterns of reliable LLM applications — Dex Horthy, HumanLayer](https://www.youtube.com/watch?v=8kMaTybvDUw)

Also you should check the [12 factor agents](https://github.com/humanlayer/12-factor-agents) repository.

## License

MIT, some commands Apache 2.0 (check each file for details).
