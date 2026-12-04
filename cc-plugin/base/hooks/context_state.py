"""Shared helpers for the context-window warning hook."""

from __future__ import annotations

import getpass
import json
import os
import pathlib
import re
from typing import Any

STATE_DIR = (
    pathlib.Path.home()
    / ".claude"
    / "plugins"
    / "desplega"
    / "context-warn-state"
)

LEVELS = ("ok", "note", "note2", "ask")


def _user_name() -> str:
    """Best-effort display name for the human running this session.

    The plugin is installed by many people, so the warning messages must not
    be hard-coded to one name. Resolution order:
      1. DESPLEGA_USER_NAME env override (explicit wins).
      2. The OS account's real name (passwd gecos), first token.
      3. The login / home-dir name, capitalized.
      4. The neutral fallback "the user".
    """
    override = os.environ.get("DESPLEGA_USER_NAME", "").strip()
    if override:
        return override
    try:
        import pwd

        gecos = pwd.getpwuid(os.getuid()).pw_gecos.split(",")[0].strip()
        if gecos:
            return gecos.split()[0]
    except Exception:
        pass
    try:
        login = (getpass.getuser() or "").strip()
    except Exception:
        login = ""
    if not login:
        login = os.path.basename(os.path.expanduser("~")).strip()
    if login and login.isascii() and login.replace("-", "").replace("_", "").isalnum():
        return login[:1].upper() + login[1:]
    return "the user"


USER = _user_name()


def state_path(session_id: str) -> pathlib.Path:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    return STATE_DIR / f"{session_id}.json"


def load_state(session_id: str) -> dict[str, Any]:
    try:
        return json.loads(state_path(session_id).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_state(session_id: str, state: dict[str, Any]) -> None:
    state_path(session_id).write_text(json.dumps(state))


def read_usage(transcript_path: str) -> tuple[int, int, str]:
    """Return (last_used, peak_used, model_id) across assistant usage records.

    ``last_used`` is the newest assistant message's token total and drives the
    current pressure classification. ``peak_used`` is the maximum ever seen in
    this transcript; since you cannot accumulate >200k tokens in a 200k window,
    a peak above 200k proves a 1M window even when the model/env signals miss
    the (display-stripped) ``[1m]`` variant.
    """
    try:
        with open(transcript_path, encoding="utf-8") as f:
            lines = f.readlines()
    except (FileNotFoundError, OSError):
        return 0, 0, ""

    last_used = 0
    peak_used = 0
    model = ""
    for line in lines:
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        msg = rec.get("message") or {}
        if msg.get("role") != "assistant":
            continue
        usage = msg.get("usage")
        if not usage:
            continue
        used = (
            int(usage.get("input_tokens") or 0)
            + int(usage.get("cache_creation_input_tokens") or 0)
            + int(usage.get("cache_read_input_tokens") or 0)
        )
        last_used = used
        if used > peak_used:
            peak_used = used
        model = str(msg.get("model") or model)
    return last_used, peak_used, model


_ENV_MODEL_KEYS = (
    "ANTHROPIC_MODEL",
    "ANTHROPIC_SMALL_FAST_MODEL",
    "_ANTHROPIC_DEFAULT_HAIKU_MODEL",
    "_ANTHROPIC_DEFAULT_SONNET_MODEL",
    "_ANTHROPIC_DEFAULT_OPUS_MODEL",
)


def _env_signals_1m() -> bool:
    """True if any Claude Code env var advertises a [1m] model variant.

    The transcript's `message.model` field drops the `[1m]` suffix (it's a
    display-only marker), so we also consult env vars that CC propagates to
    hook subprocesses when 1M variants are active.
    """
    for key in _ENV_MODEL_KEYS:
        val = os.environ.get(key, "")
        if "[1m]" in val.lower():
            return True
    return False


# Families that run with a 1M-token context window. Claude Code strips the
# "[1m]" variant suffix from everything it writes to disk (transcript + session
# store), and only SessionStart hooks receive a model field, so the
# UserPromptSubmit hook here cannot read the live variant. We therefore
# default these modern families to their 1M window; positive signals ([1m] in
# the model string or env, observed usage) only ever upgrade, never downgrade.
#
# The minor version is optional: newer IDs like "claude-sonnet-5" or
# "claude-fable-5" have no trailing "-<minor>" segment (unlike the
# "claude-opus-4-8" / "claude-sonnet-4-5-20250929" style), so it must not be
# required by the pattern.
_MODEL_RE = re.compile(r"claude-(opus|sonnet|haiku|fable)-(\d+)(?:-(\d+))?")


def _family_supports_1m(model: str) -> bool:
    m = _MODEL_RE.search((model or "").lower())
    if not m:
        return False
    family, major, minor_s = m.group(1), int(m.group(2)), m.group(3)
    minor = int(minor_s) if minor_s is not None else 0
    if family == "haiku":
        return major >= 5  # Haiku 5.5+ ships a 1M window; 4.x and older were 200k
    if major != 4:
        return major > 4  # 5.x+ assumed 1M; <4 was 200k-only
    if family == "sonnet":
        return True  # all Sonnet 4.x support the 1M context beta
    return minor >= 6  # Opus 4.6+ support the 1M context beta


def window_size(model: str, peak_used: int = 0) -> int:
    # Proven by observation: >200k tokens cannot fit a 200k window.
    if peak_used > 200_000:
        return 1_000_000
    if "[1m]" in (model or "").lower():
        return 1_000_000
    if _env_signals_1m():
        return 1_000_000
    if _family_supports_1m(model):
        return 1_000_000
    return 200_000


def classify(used: int, total: int) -> str:
    if total <= 0:
        return "ok"
    pct = used / total
    if pct >= 0.80:
        return "ask"
    if pct >= 0.75:
        return "note2"
    if pct >= 0.50:
        return "note"
    return "ok"


def level_rank(level: str) -> int:
    try:
        return LEVELS.index(level)
    except ValueError:
        return 0


def format_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if n >= 1_000:
        return f"{n // 1_000}k"
    return str(n)


def render_usage(used: int, total: int) -> tuple[str, str, int]:
    pct = round(100 * used / total) if total else 0
    return format_tokens(used), format_tokens(total), pct


BOUNDARY = (
    "A boundary is one of these events:\n"
    "- You commit a phase.\n"
    "- You open a PR.\n"
    f"- {USER} starts an unrelated topic.\n"
)


def note_msg(used: int, total: int) -> str:
    u, t, pct = render_usage(used, total)
    return (
        f"Context: {u}/{t} ({pct}%). Do not tell {USER} about this in the middle "
        f"of a step. Wait for the next boundary.\n{BOUNDARY}"
        "At the boundary, count the unrelated topics in this session.\n"
        "- If there are 2 or more topics, list each topic on one line. For each "
        "topic, give one self-contained prompt for a new session.\n"
        "- If there is 1 topic, add one line with the context usage to your "
        "message. Then continue the work."
    )


def ask_msg(used: int, total: int, flag_path: pathlib.Path) -> str:
    u, t, pct = render_usage(used, total)
    return (
        f"Context: {u}/{t} ({pct}%). Automatic compaction is near. Wait for the "
        f"next boundary.\n{BOUNDARY}"
        "At the boundary, use AskUserQuestion one time. Give these 3 options:\n"
        "1. Move the work to a new session now (split the topics or write a "
        "handoff).\n"
        "2. Continue.\n"
        "3. Continue and do not ask again.\n"
        f'If {USER} selects option 3, write {{"level":"ask","yolo":true}} to {flag_path}.'
    )


def soft_warn_for_yolo_session(used: int, total: int) -> str:
    """Used when the yolo flag is set: show usage, but do not pause."""
    u, t, pct = render_usage(used, total)
    return f"Context: {u}/{t} ({pct}%). This is a yolo session. Do not stop to ask."
