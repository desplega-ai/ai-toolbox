---
description: Keep a GitHub PR moving until it is clean on its head commit
model: inherit
argument-hint: "[PR number] [--merge] [--once] [--max-rounds N]"
---

# Babysit PR

A thin wrapper that invokes the `desplega:babysit-pr` skill. The skill runs a round loop until the PR is clean on its head commit.

## When Invoked

1. **Parse the arguments:**
   - PR number: optional. Without it, use the PR of the current branch. If the branch has no PR, the skill opens one.
   - `--merge`: merge the PR when it is done. Without this flag, the skill never merges.
   - `--once`: do one review sweep. Do not loop and do not wait.
   - `--max-rounds N`: the round limit. The default is 6.

2. **ALWAYS invoke the `desplega:babysit-pr` skill:**
   - Read `${CLAUDE_PLUGIN_ROOT}/skills/babysit-pr/SKILL.md` and follow every step. Do not use the Skill tool for this. This command has the same name as the skill, so the Skill tool returns this text, not the skill file.
   - Pass the PR number and the flags
   - Let the skill handle the loop, the waiting, and the final report

## Example Usage

```
/babysit-pr
/babysit-pr 1044
/babysit-pr 1044 --once
/babysit-pr 1044 --max-rounds 3
/babysit-pr 1044 --merge
```

To merge and clean up, `/land` is the short form of `/babysit-pr --merge`.
