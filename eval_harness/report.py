def build_success_result(task, guardrails_passed, turn, passed_tests, test_out) -> dict:
    return {
        "task": task,
        "guardrails_passed": guardrails_passed,
        "turns_taken": turn,
        "pytest_passed": passed_tests,
        "test_output": test_out if not passed_tests else "OK",
    }
