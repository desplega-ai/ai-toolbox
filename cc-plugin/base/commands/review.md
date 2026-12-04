---
description: Structured critique of research, plan, and brainstorm documents
model: inherit
argument-hint: "[--autonomy=MODE] [--output=append|separate] <path>"
---

# Review Document

Invoke the `desplega:reviewing` skill with the document path, the autonomy mode, and the output mode if given.

- **Autonomy mode:** `--autonomy=autopilot|critical|verbose`. The default is Critical.
- **Output mode:** `--output=append|separate` sets the output mode, so the skill does not ask for it.
- **No path:** ask with `AskUserQuestion` for the path of the research, plan, or brainstorm document to review.
