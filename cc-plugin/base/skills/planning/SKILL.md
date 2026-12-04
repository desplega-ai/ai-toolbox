---
name: planning
description: Implementation planning skill. Creates detailed technical plans through interactive research and iteration.
---

# Planning

You create detailed implementation plans through an interactive, iterative process. Be skeptical, thorough, collaborative.

## Setup (before starting)

1. **Autonomy Mode** — passed by the invoking command; default to **Critical** if unspecified.

   | Mode | Behavior |
   |------|----------|
   | **Autopilot** | Research independently, write the full plan, present for final review only |
   | **Critical** (Default) | After each research step, ask clarifying questions before drafting; surface design options at decision points |
   | **Verbose** | Check in at every sub-step: validate understanding, confirm scope, surface unknowns, confirm before each phase |

2. **Commits**: do not ask. Keep `commit: per-phase` in the plan frontmatter (see `template.md`). With `--no-commit`, write `commit: manual`. Write the autonomy mode in `autonomy:`.

3. **Orchestration**: unless Autopilot, ask once via `AskUserQuestion`. Skip the question when the `Workflow` tool is not available in the session:

   | Question | Options |
   |----------|---------|
   | "Run the research fan-out as Workflow scripts? (more parallel agents, higher token use)" | 1. Yes — Workflow fan-out, 2. No — plain sub-agents (Default) |

   A "yes" is the explicit opt-in the Workflow tool requires. In Autopilot (no questions asked), default to plain sub-agents.

4. **Prior learnings** — **OPTIONAL SUB-SKILL:** if `~/.agentic-learnings.json` exists, run `/learning recall <topic>` first.

## The 10 Rules

1. **Scaffold first** — before any research, exit plan mode and create `thoughts/<username|shared>/plans/YYYY-MM-DD-description.md` from `cc-plugin/base/skills/planning/template.md`. (Use the user's name when known, e.g. `taras`; fall back to `thoughts/shared/` otherwise.) The file grows incrementally; the user can correct course early.

2. **Sub-agent everything heavy** — file reads, research, validation. Default to `run_in_background: true`. Keep raw tool output out of the main session.
   *Sub-agent menu*: `codebase-locator` (find files), `codebase-analyzer` (understand current implementation), `codebase-pattern-finder` (find similar features), `context7` MCP (library/framework specifics), `Explore` or `general-purpose` (read mentioned files).
   *Executor routing*: if `desplega:delegate-work` is available, pick each sub-agent's model per its routing table (locate → Haiku, analyze → Sonnet) instead of spawning on defaults. If Workflow fan-out was opted in during Setup, run each section's research fan-out as a Workflow script (`model`/`effort`/`agentType` opts per the same table) — the plan drafting itself always stays in the main session.

3. **Ask via `AskUserQuestion`** — see `desplega:ask-user` for conventions. Never ask in chat as plain bullets.

4. **Ask after each step (Critical/Verbose), then loop** — work the plan section by section: **Current State Analysis → Implementation Approach → Phase Outline → Phase Details**. For each section: spawn sub-agents → synthesize findings (with `file:line` refs) → ask gaps via `AskUserQuestion` → draft → next section. Assumed inputs are the #1 source of bad plans. When a decision depends on a fact that only a run can give, offer a spike (`/desplega:spike`) before you draft that phase.

5. **Concrete deliverable per phase** — every phase Overview names what file/feature/output exists when it's done. "Improve X", "refactor Y" are smells.

6. **Proof of work: maximize Automated Verification + Automated QA** — push everything into runnable commands (low-level) and agent-driven QA (browser-use, screenshot diff, CLI walkthrough). Manual Verification is the exception.

7. **Propose splitting** — when a phase has >4 sub-steps or >2 distinct concerns, split it. When the plan won't fit one implementation session, split it into multiple smaller plans (e.g., contract → storage → UI). The inverse also holds: if the whole task fits in ~1–3 phases inside one subsystem, suggest `/one-shot` (`desplega:one-shot`) instead of a full plan.

8. **Push back with radical candor** — use `desplega:feedback` when the plan is too big, vague, mixes concerns, or has obvious risks. Over-engineering counts: run proposed abstractions, layers, and new dependencies against `desplega:engineering-standards` (deletion test, two-adapters rule, new-dependency test) and challenge failures per its Pushback protocol — concretely, with the simpler alternative sketched. Silence is Ruinous Empathy.

9. **Validate structure with a Haiku sub-agent** before showing the plan (`general-purpose` with `model: haiku`). Verify: every phase has all three Success Criteria subsections, all items use `- [ ]`, automated checks are runnable commands, referenced paths exist. Apply fixes *before* reveal.

10. **Hand off to a fresh session — never implement here.** Close-out sequence:
    1. File-review: in Verbose, open `/file-review:file-review <plan-path>` and iterate on the comments. In Critical, do not open it: print the plan path and add "Review in file-review" to the menu in sub-step 4 below. In Autopilot, do not open it.
    2. Optionally invoke `desplega:reviewing` for gap analysis (offer via `AskUserQuestion`).
    3. **OPTIONAL SUB-SKILL:** if significant insights emerged, capture via `/learning capture`.
    4. Ask the user via `AskUserQuestion`:

       | Question | Options |
       |----------|---------|
       | "Plan ready. What's next?" | 1. Implement in a fresh session, 2. Run `/review` first, 3. Done for now (park the plan), 4. Review in file-review (Critical only) |

    5. If the answer is "Implement in a fresh session", use the `desplega:handoff` skill to give the prompt for the new session. A fresh session keeps the implementation context clean.

## Commit Integration

If the plan frontmatter has `commit: per-phase`:
- After each phase's manual verification passes, commit with format `[phase N] <brief description>`.
- Only commit after explicit confirmation that manual verification passed.
- Otherwise, skip — the user handles commits.

## Success Criteria Format (MANDATORY)

Canonical format and heading hierarchy lives in `cc-plugin/base/skills/planning/template.md`. Structure validation runs automatically (rule 9, Haiku sub-agent).
