from collections.abc import Iterable

from platform_sdk.guardrails.checks import Issue


def format_issue(issue: Issue) -> str:
    return f"[{issue['tool']} {issue['code']}] Line {issue['line']}: {issue['message']}"


def format_feedback(issues: Iterable[Issue]) -> str:
    return (
        "Your code failed automated platform checks:\n"
        + "\n".join(f"- {format_issue(issue)}" for issue in issues)
        + "\n\nFix all issues and return the complete updated Python file in a ```python block."
    )
