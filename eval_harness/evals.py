import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from eval_harness.chat import Chat
from eval_harness.helpers import extract_code
from platform_sdk.guardrails import Guardrails


class Evals:

    def __init__(
        self,
        tasks: list[dict],
        api_url: str,
        model_name: str,
        max_turns: int = 5,
        workspace: Path | None = None,
        log_path: Path | str | None = None,
    ):
        self.tasks = tasks
        self.api_url = api_url
        self.model_name = model_name
        self.max_turns = max_turns
        self.workspace = Path(workspace) if workspace else Path.cwd()
        self.log_path = Path(log_path) if log_path else self.workspace / "tmp" / "eval_log.jsonl"
        self.results = []

    def run_pytest(self, tmp_dir: Path, test_code: str) -> tuple[bool, str]:
        (tmp_dir / "test_solution.py").write_text(test_code)
        env = os.environ.copy()
        env["PYTHONPATH"] = f"{self.workspace}:{tmp_dir}"
        res = subprocess.run(
            ["pytest", "-q", str(tmp_dir / "test_solution.py")],
            capture_output=True,
            text=True,
            env=env,
        )
        return res.returncode == 0, (res.stdout + res.stderr).strip()

    def log_turn(self, record: dict) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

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
            guardrails = None

            for turn in range(1, self.max_turns + 1):
                chat = Chat(self.api_url, self.model_name, messages, timeout=1200)
                chat.run()
                messages.append({"role": "assistant", "content": chat.response})

                code = extract_code(chat.response)
                tmp_dir = self.workspace / "tmp"
                tmp_dir.mkdir(exist_ok=True)
                if not code:
                    print("WARNING: empty code extracted from model response")
                    raw = getattr(chat, "raw_response", None)
                    (tmp_dir / "last_response.json").write_text(
                        json.dumps(raw, indent=2, ensure_ascii=False)
                    )

                code_path = tmp_dir / "solution.py"
                print(code_path)
                code_path.write_text(code)

                guardrails = Guardrails(config_root=self.workspace)
                guardrails.run(code_path)
                if guardrails.errors:
                    last_guardrails_passed = False
                    last_errors = guardrails.errors
                    passed_tests = None
                    test_out = None
                    feedback = guardrails.feedback()
                    status = "guardrails_failed"
                else:
                    last_guardrails_passed = True
                    last_errors = []
                    passed_tests, test_out = self.run_pytest(tmp_dir, task["test_code"])
                    last_test_out = test_out
                    if passed_tests:
                        result = guardrails.run_success(task["id"], True, turn, True, test_out)
                        print(result)
                        self.results.append(result)
                        self.log_turn({
                            "ts": datetime.now(timezone.utc).isoformat(),
                            "task": task["id"],
                            "turn": turn,
                            "model": self.model_name,
                            "assistant_output": chat.response,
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

                self.log_turn({
                    "ts": datetime.now(timezone.utc).isoformat(),
                    "task": task["id"],
                    "turn": turn,
                    "model": self.model_name,
                    "assistant_output": chat.response,
                    "extracted_code": code,
                    "guardrails_passed": last_guardrails_passed,
                    "guardrail_errors": guardrails.errors,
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

        return
