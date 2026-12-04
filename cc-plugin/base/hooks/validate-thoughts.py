#!/usr/bin/env python3
"""PreToolUse hook to validate writes to thoughts directories.

For Write and Edit operations on a path that contains /thoughts/:
1. The path must match its subdirectory in KINDS, for example
   thoughts/{username|agentId|shared}/research/YYYY-MM-DD-topic.md.
2. Write content must start with YAML frontmatter.
3. Files under an assets/ folder of a subdirectory skip both checks
   (e.g. thoughts/{...}/brainstorms/assets/wireframe.png).

Exit codes:
- 0: Allow operation
- 2: Block operation (stderr fed to Claude for correction)
"""

import json
import re
import sys

# Each thoughts subdirectory: (folder, label in the error text, file-name regex).
# The order is the check order. The first folder found in the path decides.
DATE = r'\d{4}-\d{2}-\d{2}-[\w-]+'
KINDS = (
    ("research", "research", DATE + r'\.md'),
    # Plans: linear YYYY-MM-DD-topic.md, or legacy DAG YYYY-MM-DD-topic/{root|step-N}.md.
    ("plans", "plan", DATE + r'(?:\.md|/(?:root|step-\d+)\.md)'),
    ("brainstorms", "brainstorm", DATE + r'\.md'),
    ("qa", "QA", DATE + r'\.md'),
    ("questions", "questions", DATE + r'\.md'),
    ("learnings", "learnings", DATE + r'\.md'),
    ("plans-yolo", "yolo-plan", DATE + r'\.md'),
    ("reviews", "review", DATE + r'\.md'),
    ("spikes", "spike", DATE + r'\.md'),
    ("handoffs", "handoff", DATE + r'\.md'),
    # Design docs are living per-system docs: named by system slug, not dated.
    ("design-docs", "design-doc", r'[\w-]+\.md'),
)
EXPECTED_NAME = {
    "design-docs": "system-slug.md (no date prefix \u2014 design docs are living docs)",
}

# Screenshots, wireframes and recordings that support a doc live in an assets/
# folder next to it. They have no date prefix and no frontmatter.
ASSETS_PATTERN = re.compile(
    r'thoughts/[^/]+/(?:' + '|'.join(re.escape(k[0]) for k in KINDS) + r')/assets/[^/]'
)


def validate_path(file_path: str) -> tuple[bool, str]:
    """Return (is_valid, error_message) for a path under thoughts/."""
    for folder, label, name in KINDS:
        if f"/{folder}/" not in file_path:
            continue
        if re.search(rf'thoughts/[^/]+/{re.escape(folder)}/{name}$', file_path):
            return True, ""
        expected = EXPECTED_NAME.get(folder, "YYYY-MM-DD-topic-slug.md")
        return False, (
            f"Invalid {label} path format.\n"
            f"Expected: thoughts/{{username|agentId|shared}}/{folder}/{expected}\n"
            f"Got: {file_path}"
        )
    return False, (
        "Invalid thoughts subdirectory.\n"
        "Thoughts files must be in 'research', 'plans', 'plans-yolo', 'brainstorms', 'qa', 'questions', 'learnings', 'reviews', 'spikes', 'handoffs', or 'design-docs' subdirectory.\n"
        f"Got: {file_path}"
    )


def validate_frontmatter(content: str) -> tuple[bool, str]:
    """Validate that the content has proper YAML frontmatter.

    Args:
        content: The file content being written

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not content.strip().startswith("---"):
        return False, (
            "Thoughts files must start with YAML frontmatter.\n"
            "Expected format:\n"
            "---\n"
            "date: YYYY-MM-DDTHH:MM:SSZ\n"
            "topic: \"Topic Title\"\n"
            "...\n"
            "---\n"
            "\n"
            "# Content here"
        )

    # Check for closing frontmatter delimiter
    lines = content.split('\n')
    if len(lines) < 3:
        return False, "Frontmatter must have at least opening and closing delimiters (---)"

    # Find the closing delimiter (skip the first line which is the opening ---)
    found_closing = False
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            found_closing = True
            break

    if not found_closing:
        return False, "Frontmatter must have a closing delimiter (---)"

    return True, ""


def main():
    """Main hook entry point."""
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        # If we can't parse the input, allow the operation
        # (fail open for non-standard inputs)
        sys.exit(0)

    tool_name = data.get("tool_name")
    tool_input = data.get("tool_input", {})

    # Only process Write and Edit operations
    if tool_name not in ("Write", "Edit"):
        sys.exit(0)

    file_path = tool_input.get("file_path", "")

    # Only validate thoughts directory writes
    if "/thoughts/" not in file_path:
        sys.exit(0)

    # Supporting artifacts skip path and frontmatter validation
    if ASSETS_PATTERN.search(file_path):
        sys.exit(0)

    # Validate path structure
    is_valid, error_msg = validate_path(file_path)
    if not is_valid:
        print(error_msg, file=sys.stderr)
        sys.exit(2)

    # For Write operations, also validate frontmatter
    if tool_name == "Write":
        content = tool_input.get("content", "")
        is_valid, error_msg = validate_frontmatter(content)
        if not is_valid:
            print(error_msg, file=sys.stderr)
            sys.exit(2)

    # All validations passed
    sys.exit(0)


if __name__ == "__main__":
    main()
