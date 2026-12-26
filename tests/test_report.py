from eval_harness.report import build_success_result


def test_build_success_result_on_pass():
    assert build_success_result("t1", True, 2, True, "2 passed in 0.01s") == {
        "task": "t1",
        "guardrails_passed": True,
        "turns_taken": 2,
        "pytest_passed": True,
        "test_output": "OK",
    }


def test_build_success_result_on_test_failure():
    assert build_success_result("t1", True, 3, False, "1 failed") == {
        "task": "t1",
        "guardrails_passed": True,
        "turns_taken": 3,
        "pytest_passed": False,
        "test_output": "1 failed",
    }
