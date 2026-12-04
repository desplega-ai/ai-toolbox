---
description: Create detailed implementation plans through interactive research and iteration
model: inherit
argument-hint: "[--autonomy=MODE] [--no-commit] [file_or_task]"
---

# Create Plan

Invoke the `desplega:planning` skill with the file paths or the task description, the autonomy mode, and `--no-commit` if given.

- **Autonomy mode:** `--autonomy=autopilot|critical|verbose`. Without the flag, use the `autonomy:` frontmatter of the given file. Else use Critical, with no question.
- **No input:** ask with `AskUserQuestion` for the task description, its constraints or specific requirements, and any related research or earlier work.
