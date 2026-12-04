#!/usr/bin/env python3
"""UserPromptSubmit hook: nudge Claude about context-window pressure.

Emits at most one additionalContext message per upward threshold crossing.
Thresholds (same for every window size):
  - >=50% note, >=75% note2: a silent note for the next boundary
  - >=80% ask: one AskUserQuestion at the next boundary
If the per-session yolo flag is set, every level gives a single usage line.
"""

from __future__ import annotations

import json
import sys

from context_state import (
    ask_msg,
    classify,
    level_rank,
    load_state,
    note_msg,
    read_usage,
    save_state,
    soft_warn_for_yolo_session,
    state_path,
    window_size,
)


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)

    session_id = data.get("session_id")
    transcript_path = data.get("transcript_path")
    if not session_id or not transcript_path:
        sys.exit(0)

    used, peak, model = read_usage(transcript_path)
    if used <= 0:
        sys.exit(0)

    total = window_size(model, peak)
    level = classify(used, total)

    state = load_state(session_id)
    prev_level = state.get("level", "ok")
    yolo = bool(state.get("yolo"))

    if level == "ok":
        sys.exit(0)

    if level_rank(level) <= level_rank(prev_level):
        sys.exit(0)

    state["level"] = level
    save_state(session_id, state)

    flag_path = state_path(session_id)

    if yolo:
        message = soft_warn_for_yolo_session(used, total)
    elif level in ("note", "note2"):
        message = note_msg(used, total)
    else:
        message = ask_msg(used, total, flag_path)

    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "UserPromptSubmit",
                    "additionalContext": message,
                }
            }
        )
    )
    sys.exit(0)


if __name__ == "__main__":
    main()
