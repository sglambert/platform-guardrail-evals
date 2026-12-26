from eval_harness.eval_runner import EvalRunner


class FakeModel:
    def __init__(self):
        self.calls = 0

    def run(self, messages):
        self.calls += 1
        return "```python\ndef f():\n    return 1\n```"


class FakeExtractor:
    def __init__(self):
        self.calls = 0

    def run(self, text):
        self.calls += 1
        return "def f():\n    return 1\n"


class FakeGuardrails:
    def __init__(self):
        self.errors = []
        self.calls = 0

    def run(self, code_path):
        self.calls += 1

    def feedback(self):
        return "guardrail feedback"

    def run_success(self, task, guardrails_passed, turn, passed_tests, test_out):
        return {
            "task": task,
            "guardrails_passed": guardrails_passed,
            "turns_taken": turn,
            "pytest_passed": passed_tests,
            "test_output": "OK",
        }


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
