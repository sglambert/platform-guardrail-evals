import json
from datetime import datetime, timezone
from pathlib import Path

from eval_harness.code_extractor import MarkdownCodeExtractor
from eval_harness.logger import JsonlRunLogger
from eval_harness.model_client import ChatModelClient
from eval_harness.report import build_success_result
from eval_harness.test_runner import PytestRunner
from platform_sdk.guardrails import Guardrails, format_feedback, format_issue


class EvalRunner:
    """Runs the eval loop by coordinating the model, checks, tests, and logging."""

    def __init__(
        self,
        tasks: list[dict],
        api_url: str,
        model_name: str,
        max_turns: int = 5,
        workspace: Path | None = None,
        log_path: Path | str | None = None,
        model_client=None,
        code_extractor=None,
        guardrails=None,
        test_runner=None,
        logger=None,
    ):
        self.tasks = tasks
        self.api_url = api_url
        self.model_name = model_name
        self.max_turns = max_turns
        self.workspace = Path(workspace) if workspace else Path.cwd()
        self.log_path = Path(log_path) if log_path else self.workspace / "tmp" / "eval_log.jsonl"
        self.model_client = model_client or ChatModelClient(api_url, model_name, timeout=1200)
        self.code_extractor = code_extractor or MarkdownCodeExtractor()
        self.guardrails = guardrails or Guardrails(config_root=self.workspace)
        self.test_runner = test_runner or PytestRunner(self.workspace)
        self.logger = logger or JsonlRunLogger(self.log_path)
        self.results = []

    def run(self) -> None:
        for task in self.tasks:
            messages = [
                {"role": "system", "content": "You are a senior Python engineer. Output only clean Python code. /no_think"},
                {"role": "user", "content": task["prompt"] + "\n/no_think"},
            ]
            result = None
            last_guardrails_passed = False
            last_test_out = ""
            last_errors: list[str] = []

            for turn in range(1, self.max_turns + 1):
                response = self.model_client.run(messages)
                messages.append({"role": "assistant", "content": response})

                code = self.code_extractor.run(response)
                tmp_dir = self.workspace / "tmp"
                tmp_dir.mkdir(exist_ok=True)
                if not code:
                    print("WARNING: empty code extracted from model response")
                    raw = getattr(self.model_client, "raw_response", None)
                    (tmp_dir / "last_response.json").write_text(
                        json.dumps(raw, indent=2, ensure_ascii=False)
                    )

                code_path = tmp_dir / "solution.py"
                print(code_path)
                code_path.write_text(code)

                issues = self.guardrails.run(code_path)
                if issues:
                    last_guardrails_passed = False
                    last_errors = [format_issue(issue) for issue in issues]
                    passed_tests = None
                    test_out = None
                    feedback = format_feedback(issues)
                    status = "guardrails_failed"
                else:
                    last_guardrails_passed = True
                    last_errors = []
                    passed_tests, test_out = self.test_runner.run(code_path, task["test_code"])
                    last_test_out = test_out
                    if passed_tests:
                        result = build_success_result(task["id"], True, turn, True, test_out)
                        print(result)
                        self.results.append(result)
                        self.logger.run({
                            "ts": datetime.now(timezone.utc).isoformat(),
                            "task": task["id"],
                            "turn": turn,
                            "model": self.model_name,
                            "assistant_output": response,
                            "extracted_code": code,
                            "guardrails_passed": True,
                            "guardrail_errors": [],
                            "pytest_passed": True,
                            "test_output": test_out,
                            "feedback": None,
                            "status": "passed",
                        })
                        break
                    feedback = (
                        "Your code passed guardrails but failed tests:\n"
                        + test_out
                        + "\n\nFix the code and return the complete updated Python file in a ```python block."
                    )
                    status = "tests_failed"

                self.logger.run({
                    "ts": datetime.now(timezone.utc).isoformat(),
                    "task": task["id"],
                    "turn": turn,
                    "model": self.model_name,
                    "assistant_output": response,
                    "extracted_code": code,
                    "guardrails_passed": last_guardrails_passed,
                    "guardrail_errors": [format_issue(issue) for issue in issues],
                    "pytest_passed": passed_tests,
                    "test_output": test_out,
                    "feedback": feedback,
                    "status": status,
                })

                messages.append({"role": "user", "content": feedback})

            if result is None:
                result = {
                    "task": task["id"],
                    "guardrails_passed": last_guardrails_passed,
                    "turns_taken": self.max_turns,
                    "pytest_passed": False,
                    "last_errors": last_errors,
                    "test_output": last_test_out,
                }
                self.results.append(result)
