---
description: Document codebase as-is with thoughts directory for historical context
model: inherit
argument-hint: "[--autonomy=MODE] [query]"
allowed-tools: Read, Grep, Glob
---

# Research Codebase

Invoke the `desplega:researching` skill with the research query (the text after the flag) and the autonomy mode.

- **Autonomy mode:** `--autonomy=autopilot|critical|verbose`. Without the flag, use the `autonomy:` frontmatter of the document. Else use Critical, with no question.
- **No query:** ask with `AskUserQuestion` for the research question.
