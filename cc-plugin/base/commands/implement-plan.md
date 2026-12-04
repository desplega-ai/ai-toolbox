---
description: Implement technical plans from a predefined plan file
model: inherit
argument-hint: "[--autonomy=MODE] [plan_path]"
---

# Implement Plan

Invoke the `desplega:implementing` skill with the plan file path and the autonomy mode.

- **Autonomy mode:** `--autonomy=autopilot|critical|verbose`. Without the flag, use the `autonomy:` frontmatter of the plan. Else use Critical, with no question.
- **No plan path:** ask with `AskUserQuestion` for the path of the plan to implement.
