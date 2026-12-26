from platform_sdk.guardrails import format_feedback, format_issue


def test_format_issue():
    issue = {"tool": "Ruff", "code": "TID251", "line": 4, "message": "banned import"}
    assert format_issue(issue) == "[Ruff TID251] Line 4: banned import"


def test_format_feedback():
    issues = [
        {"tool": "Ruff", "code": "F401", "line": 2, "message": "unused import"},
        {"tool": "Semgrep", "code": "no-raw-sql-strings", "line": "?", "message": "raw sql"},
    ]
    assert format_feedback(issues) == (
        "Your code failed automated platform checks:\n"
        "- [Ruff F401] Line 2: unused import\n"
        "- [Semgrep no-raw-sql-strings] Line ?: raw sql\n"
        "\nFix all issues and return the complete updated Python file in a ```python block."
    )
