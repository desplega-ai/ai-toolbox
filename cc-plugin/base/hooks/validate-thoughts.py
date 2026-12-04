#!/usr/bin/env python3
"""PreToolUse hook to validate writes to thoughts directories.

This hook intercepts Write and Edit operations targeting thoughts directories
and validates:
1. Path structure: thoughts/{username|agentId|shared}/{research|plans|plans-yolo|brainstorms|qa|questions|learnings|reviews|spikes|handoffs}/YYYY-MM-DD-topic.md
   (design-docs/ is the exception: thoughts/{...}/design-docs/system-slug.md — living docs, no date prefix)
2. File format: Must have YAML frontmatter (for Write operations)
3. Exception: any file under an assets/ folder of a thoughts subdirectory
   (e.g. thoughts/{...}/brainstorms/assets/wireframe.png) skips both checks.

Exit codes:
- 0: Allow operation
- 2: Block operation (stderr fed to Claude for correction)
"""

import json
import re
import sys

# Screenshots, wireframes and recordings that support a doc live in an assets/
# folder next to it. They have no date prefix and no frontmatter.
ASSETS_PATTERN = re.compile(
    r'thoughts/[^/]+/(?:research|plans|plans-yolo|brainstorms|qa|questions|learnings|reviews|spikes|handoffs|design-docs)/assets/[^/]'
)


def validate_path(file_path: str) -> tuple[bool, str]:
    """Validate that the file path matches expected thoughts directory patterns.

    Args:
        file_path: The file path being written to

    Returns:
        Tuple of (is_valid, error_message)
    """
    # Pattern for valid thoughts paths
    # Plans accept two shapes:
    #   - linear (planning skill):   thoughts/{user|shared}/plans/YYYY-MM-DD-topic.md
    #   - DAG (v-planning skill):    thoughts/{user|shared}/plans/YYYY-MM-DD-topic/{root|step-N}.md
    research_pattern = r'thoughts/[^/]+/research/\d{4}-\d{2}-\d{2}-[\w-]+\.md$'
    plans_pattern = r'thoughts/[^/]+/plans/\d{4}-\d{2}-\d{2}-[\w-]+(?:\.md|/(?:root|step-\d+)\.md)$'
    plans_yolo_pattern = r'thoughts/[^/]+/plans-yolo/\d{4}-\d{2}-\d{2}-[\w-]+\.md$'
    brainstorms_pattern = r'thoughts/[^/]+/brainstorms/\d{4}-\d{2}-\d{2}-[\w-]+\.md$'
    qa_pattern = r'thoughts/[^/]+/qa/\d{4}-\d{2}-\d{2}-[\w-]+\.md$'
    questions_pattern = r'thoughts/[^/]+/questions/\d{4}-\d{2}-\d{2}-[\w-]+\.md$'
    learnings_pattern = r'thoughts/[^/]+/learnings/\d{4}-\d{2}-\d{2}-[\w-]+\.md$'
    reviews_pattern = r'thoughts/[^/]+/reviews/\d{4}-\d{2}-\d{2}-[\w-]+\.md$'
    spikes_pattern = r'thoughts/[^/]+/spikes/\d{4}-\d{2}-\d{2}-[\w-]+\.md$'
    handoffs_pattern = r'thoughts/[^/]+/handoffs/\d{4}-\d{2}-\d{2}-[\w-]+\.md$'
    # Design docs are living per-system docs — named by system slug, not dated
    design_docs_pattern = r'thoughts/[^/]+/design-docs/[\w-]+\.md$'

    if "/research/" in file_path:
        if not re.search(research_pattern, file_path):
            return False, (
                "Invalid research path format.\n"
                "Expected: thoughts/{username|agentId|shared}/research/YYYY-MM-DD-topic-slug.md\n"
                f"Got: {file_path}"
            )
    elif "/plans/" in file_path:
        if not re.search(plans_pattern, file_path):
            return False, (
                "Invalid plan path format.\n"
                "Expected: thoughts/{username|agentId|shared}/plans/YYYY-MM-DD-topic-slug.md\n"
                f"Got: {file_path}"
            )
    elif "/brainstorms/" in file_path:
        if not re.search(brainstorms_pattern, file_path):
            return False, (
                "Invalid brainstorm path format.\n"
                "Expected: thoughts/{username|agentId|shared}/brainstorms/YYYY-MM-DD-topic-slug.md\n"
                f"Got: {file_path}"
            )
    elif "/qa/" in file_path:
        if not re.search(qa_pattern, file_path):
            return False, (
                "Invalid QA path format.\n"
                "Expected: thoughts/{username|agentId|shared}/qa/YYYY-MM-DD-topic-slug.md\n"
                f"Got: {file_path}"
            )
    elif "/questions/" in file_path:
        if not re.search(questions_pattern, file_path):
            return False, (
                "Invalid questions path format.\n"
                "Expected: thoughts/{username|agentId|shared}/questions/YYYY-MM-DD-topic-slug.md\n"
                f"Got: {file_path}"
            )
    elif "/learnings/" in file_path:
        if not re.search(learnings_pattern, file_path):
            return False, (
                "Invalid learnings path format.\n"
                "Expected: thoughts/{username|agentId|shared}/learnings/YYYY-MM-DD-topic-slug.md\n"
                f"Got: {file_path}"
            )
    elif "/plans-yolo/" in file_path:
        if not re.search(plans_yolo_pattern, file_path):
            return False, (
                "Invalid yolo-plan path format.\n"
                "Expected: thoughts/{username|agentId|shared}/plans-yolo/YYYY-MM-DD-topic-slug.md\n"
                f"Got: {file_path}"
            )
    elif "/reviews/" in file_path:
        if not re.search(reviews_pattern, file_path):
            return False, (
                "Invalid review path format.\n"
                "Expected: thoughts/{username|agentId|shared}/reviews/YYYY-MM-DD-topic-slug.md\n"
                f"Got: {file_path}"
            )
    elif "/spikes/" in file_path:
        if not re.search(spikes_pattern, file_path):
            return False, (
                "Invalid spike path format.\n"
                "Expected: thoughts/{username|agentId|shared}/spikes/YYYY-MM-DD-topic-slug.md\n"
                f"Got: {file_path}"
            )
    elif "/handoffs/" in file_path:
        if not re.search(handoffs_pattern, file_path):
            return False, (
                "Invalid handoff path format.\n"
                "Expected: thoughts/{username|agentId|shared}/handoffs/YYYY-MM-DD-topic-slug.md\n"
                f"Got: {file_path}"
            )
    elif "/design-docs/" in file_path:
        if not re.search(design_docs_pattern, file_path):
            return False, (
                "Invalid design-doc path format.\n"
                "Expected: thoughts/{username|agentId|shared}/design-docs/system-slug.md (no date prefix — design docs are living docs)\n"
                f"Got: {file_path}"
            )
    else:
        return False, (
            "Invalid thoughts subdirectory.\n"
            "Thoughts files must be in 'research', 'plans', 'plans-yolo', 'brainstorms', 'qa', 'questions', 'learnings', 'reviews', 'spikes', 'handoffs', or 'design-docs' subdirectory.\n"
            f"Got: {file_path}"
        )

    return True, ""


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
