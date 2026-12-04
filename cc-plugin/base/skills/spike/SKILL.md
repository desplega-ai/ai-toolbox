---
name: spike
description: A time-boxed experiment that answers one question with the least work. It runs in an isolated worktree, writes a short report, and ends with a choice to promote, iterate, or drop. Use when the user says "spike", "bg spike", "little spike", "quick prototype", "PoC", "experiment", "try it quickly", or "do a few variants", or invokes /spike.
---

# Spike

A spike answers one question with the least work. Spike code is not production code. The output is a report and a decision.

## Step 1: Frame

Get these 4 items from the request:

- **Question**: the one question that the spike answers.
- **Stop rule**: the result that ends the spike.
- **Cap**: the limit on time and money. Default: 1 hour, no paid infra.
- **Kind**: `code`, `ui-variants`, or `infra`.

Ask only for the missing items, in one `AskUserQuestion` call (see `desplega:ask-user`). If the user says not to ask, infer the missing items, use the defaults, and write them in the report.

## Step 2: Isolate

An option is one candidate answer. Make one worktree for each option that needs its own code. One benchmark script that compares all options needs one worktree.

Run the commands from the root of the main tree (`git rev-parse --show-toplevel`). Start each worktree from the latest main:

```bash
git fetch origin
git worktree add -b spike/<slug> ../<repo>-spike-<slug> origin/main
```

If `origin/main` does not exist (for example, the repo has no `origin` remote), use the branch that is checked out in the main tree as the base. If the branch or the path exists already, add a number to the slug (`<slug>-2`). Do not reuse or force them.

If the harness has a worktree tool or a delegation tool, use it. Run each option in a background sub-agent. Run the options in parallel. Pick the executor for each option with `desplega:delegate-work`.

## Step 3: Run

Do the least work that answers the question. Do not write tests. Do not polish.

- `ui-variants`: make N static HTML files. Each file must open from disk with no server and no build.
- `infra`: record each resource at the time that you create it: name, provider, region, cost.

Stop when the result meets the stop rule. If the spike reaches the cap, stop and tell the user at once.

## Step 4: Report

The report file is a required output of this skill. It is not optional documentation. Write it for every spike: also for a short spike, also when the user picks Drop, and also when no `thoughts/` folder exists yet. A chat summary does not replace the file.

Write the report in the main tree, not in a spike worktree: `thoughts/<username|shared>/spikes/YYYY-MM-DD-<slug>.md`. Use the name of the user when you know it. Else use `shared`.

```markdown
---
date: YYYY-MM-DD
topic: "<question>"
verdict: go | no-go | unclear
---

# Spike: <question>

## Verdict
<go | no-go | unclear>: <one line>

## Evidence
Numbers, commands, and output that support the verdict.

## Surprises

## Keep
Files and snippets to use again, with paths.

## Resources
Each worktree, branch, dev server, and infra resource that the spike created, and its state.

## Cost
Time and money that the spike used, against the cap.
```

Then give a short summary in chat, with the paths to open.

## Step 5: End

Write the report before this step. Ask one `AskUserQuestion`. If the request already gives the choice, do not ask. If the user said not to ask, use Drop.

| Question | Options |
|----------|---------|
| "Spike done. What next?" | 1. Promote to a plan or a one-shot, 2. Promote to a draft PR from the spike branch, 3. Iterate (one more round in the same worktree), 4. Drop |

For option 1, give the `/desplega:create-plan` or `/desplega:one-shot` command with the report path. Use `/desplega:one-shot` only for 3 phases or fewer in one subsystem.

Then remove the spike resources:

1. In all cases, stop the dev servers and delete the infra.
2. Copy each file in the Keep section into `thoughts/<username|shared>/spikes/assets/<slug>/`. Change its path in the report.
3. Remove each spike worktree and its branch (`git worktree remove`, `git branch -D`). Do not do this for option 2 or option 3. Use `--force` only after step 2.
4. Update the Resources section of the report with the final state of each resource. Do not delete the report.

## Rules

- Do not merge spike code into a feature branch. Implement the change again, or copy the named files.
- Before each push, check the diff for secrets, customer names, and production data. Push only the files that the PR needs. Do not push bulk mockup files.
- Do not end without the report file.
- Do not end with a spike worktree that the report does not list.
