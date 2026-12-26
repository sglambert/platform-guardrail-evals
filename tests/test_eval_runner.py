from eval_harness.eval_runner import EvalRunner
from platform_sdk.guardrails import format_feedback, format_issue


class FakeModel:
    def __init__(self):
        self.calls = 0
        self.messages = []

    def run(self, messages):
        self.calls += 1
        self.messages = messages
        return "```python\ndef f():\n    return 1\n```"


class FakeExtractor:
    def __init__(self):
        self.calls = 0

    def run(self, text):
        self.calls += 1
        return "def f():\n    return 1\n"


class FakeGuardrails:
    def __init__(self, issues=None):
        self.issues = issues or []
        self.calls = 0

    def run(self, code_path):
        self.calls += 1
        return self.issues


class FakeTestRunner:
    def __init__(self):
        self.calls = 0

    def run(self, code_path, test_code):
        self.calls += 1
        return True, "OK"


class FakeLogger:
    def __init__(self):
        self.events = []

    def run(self, event):
        self.events.append(event)


def test_injected_components_pass(tmp_path):
    model = FakeModel()
    extractor = FakeExtractor()
    guardrails = FakeGuardrails()
    test_runner = FakeTestRunner()
    logger = FakeLogger()

    runner = EvalRunner(
        tasks=[{"id": "t1", "prompt": "write f", "test_code": "def test_f(): pass"}],
        api_url="http://unused",
        model_name="fake-model",
        workspace=tmp_path,
        model_client=model,
        code_extractor=extractor,
        guardrails=guardrails,
        test_runner=test_runner,
        logger=logger,
    )
    runner.run()

    assert model.calls == 1
    assert extractor.calls == 1
    assert guardrails.calls == 1
    assert test_runner.calls == 1
    assert len(logger.events) == 1
    assert logger.events[0]["status"] == "passed"
    assert logger.events[0]["guardrails_passed"] is True
    assert runner.results == [
        {
            "task": "t1",
            "guardrails_passed": True,
            "turns_taken": 1,
            "pytest_passed": True,
            "test_output": "OK",
        }
    ]


def test_guardrails_failure_sends_formatted_feedback(tmp_path):
    issues = [
        {"tool": "Ruff", "code": "F401", "line": 2, "message": "unused import"},
        {"tool": "Semgrep", "code": "no-raw-sql-strings", "line": "?", "message": "raw sql"},
    ]
    model = FakeModel()
    extractor = FakeExtractor()
    guardrails = FakeGuardrails(issues=issues)
    test_runner = FakeTestRunner()
    logger = FakeLogger()

    runner = EvalRunner(
        tasks=[{"id": "t1", "prompt": "write f", "test_code": "def test_f(): pass"}],
        api_url="http://unused",
        model_name="fake-model",
        max_turns=1,
        workspace=tmp_path,
        model_client=model,
        code_extractor=extractor,
        guardrails=guardrails,
        test_runner=test_runner,
        logger=logger,
    )
    runner.run()

    expected_errors = [format_issue(issue) for issue in issues]
    assert guardrails.calls == 1
    assert test_runner.calls == 0
    assert {"role": "user", "content": format_feedback(issues)} in model.messages
    assert len(logger.events) == 1
    assert logger.events[0]["status"] == "guardrails_failed"
    assert logger.events[0]["guardrails_passed"] is False
    assert logger.events[0]["guardrail_errors"] == expected_errors
    assert logger.events[0]["feedback"] == format_feedback(issues)
    assert runner.results == [
        {
            "task": "t1",
            "guardrails_passed": False,
            "turns_taken": 1,
            "pytest_passed": False,
            "last_errors": expected_errors,
            "test_output": "",
        }
    ]
