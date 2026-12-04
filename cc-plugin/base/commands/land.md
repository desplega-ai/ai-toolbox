---
description: Merge a GitHub PR when it is clean, then clean up the local checkout
model: inherit
argument-hint: "[PR number] [--max-rounds N]"
---

# Land

A thin alias for `/babysit-pr --merge`. The `desplega:babysit-pr` skill keeps the PR moving, merges it when it is done, and then cleans up.

## When Invoked

1. **ALWAYS invoke the `desplega:babysit-pr` skill with `--merge`:**
   - Read `${CLAUDE_PLUGIN_ROOT}/skills/babysit-pr/SKILL.md` and follow every step. Do not use the Skill tool for this. The Skill tool can return the text of the `babysit-pr` command, not the skill file.
   - Pass the PR number and the flags, and add `--merge`

2. **If no PR is given and the current branch has no PR:**
   - The skill opens one. Then it continues with `--merge`.

## Example Usage

```
/land
/land 1044
/land 1044 --max-rounds 3
```
