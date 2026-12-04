"""Tests for the context-window hook thresholds and messages."""

from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

HOOKS_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HOOKS_DIR))

from context_state import ask_msg, classify, note_msg  # noqa: E402


class ClassifyTest(unittest.TestCase):
    CASES = ((49, "ok"), (50, "note"), (74, "note"), (75, "note2"), (79, "note2"), (80, "ask"))

    def test_thresholds(self) -> None:
        for total in (1_000_000, 200_000):
            for pct, expected in self.CASES:
                with self.subTest(total=total, pct=pct):
                    self.assertEqual(classify(total * pct // 100, total), expected)


class MessageTest(unittest.TestCase):
    def test_note_does_not_ask(self) -> None:
        self.assertNotIn("AskUserQuestion", note_msg(520_000, 1_000_000))

    def test_ask_has_flag_path(self) -> None:
        flag = pathlib.Path("/tmp/some-session.json")
        self.assertIn(str(flag), ask_msg(810_000, 1_000_000, flag))


class HookRunTest(unittest.TestCase):
    def test_second_run_is_silent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            transcript = pathlib.Path(tmp) / "transcript.jsonl"
            record = {
                "message": {
                    "role": "assistant",
                    "model": "claude-opus-4-8",
                    "usage": {"input_tokens": 520_000},
                }
            }
            transcript.write_text(json.dumps(record) + "\n")
            stdin = json.dumps({"session_id": "test", "transcript_path": str(transcript)})
            env = {**os.environ, "HOME": tmp}

            def run() -> str:
                return subprocess.run(
                    [sys.executable, str(HOOKS_DIR / "context_warn.py")],
                    input=stdin,
                    capture_output=True,
                    text=True,
                    env=env,
                    check=True,
                ).stdout

            self.assertIn("additionalContext", run())
            self.assertEqual(run(), "")


if __name__ == "__main__":
    unittest.main()
