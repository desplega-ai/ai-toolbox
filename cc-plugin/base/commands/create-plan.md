---
description: Create detailed implementation plans through interactive research and iteration
model: inherit
argument-hint: "[--autonomy=MODE] [--no-commit] [file_or_task]"
---

# Create Plan

A thin wrapper that invokes the `desplega:planning` skill with autonomy controls.

## When Invoked

1. **Parse autonomy mode from arguments:**
   - Check for `--autonomy=autopilot|critical|verbose` flag
   - If provided file has `autonomy:` in frontmatter, use that as default
   - Otherwise, use Critical. Do not ask.

   Check for `--no-commit`. Pass it to the skill.

2. **ALWAYS invoke the `desplega:planning` skill:**
   - Pass any file paths or task descriptions
   - Pass the autonomy mode determined above, and `--no-commit` if given
   - Let the skill handle all planning logic

3. **If no input provided:**
   - Respond with:
   ```
   I'll help you create a detailed implementation plan. Please provide:
   1. The task description
   2. Any relevant context, constraints, or specific requirements
   3. Links to related research or previous implementations
   ```

## Example Usage

```
/create-plan @thoughts/<username|shared>/research/my-feature.md
/create-plan --autonomy=autopilot implement user authentication
/create-plan --autonomy=verbose add caching layer
/create-plan --no-commit fix the retry loop
```
