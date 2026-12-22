import json
import os
import subprocess
from pathlib import Path

from chat import Chat
from guardrails import Guardrails
from helpers import extract_code


class Evals:

    def __init__(
        self,
        tasks: list[dict],
        api_url: str,
        model_name: str,
        max_turns: int = 5,
        workspace: Path | None = None,
    ):
        self.tasks = tasks
        self.api_url = api_url
        self.model_name = model_name
        self.max_turns = max_turns
        self.workspace = Path(workspace) if workspace else Path(__file__).parent.resolve()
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

    def run(self)-> None:
        for task in self.tasks:
            messages = [
                {"role": "system", "content": "You are a senior Python engineer. Output only clean Python code. /no_think"},
                {"role": "user", "content": task["prompt"] + "\n/no_think"},
            ]
            result = None
            last_guardrails_passed = False
            last_test_out = ""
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
                    feedback = guardrails.feedback()
                else:
                    last_guardrails_passed = True
                    passed_tests, test_out = self.run_pytest(tmp_dir, task["test_code"])
                    last_test_out = test_out
                    if passed_tests:
                        result = guardrails.run_success(task["id"], True, turn, True, test_out)
                        print(result)
                        self.results.append(result)
                        break
                    feedback = (
                        "Your code passed guardrails but failed tests:\n"
                        + test_out
                        + "\n\nFix the code and return the complete updated Python file in a ```python block."
                    )

                messages.append({"role": "user", "content": feedback})

            if result is None:
                result = {
                    "task": task["id"],
                    "guardrails_passed": last_guardrails_passed,
                    "turns_taken": self.max_turns,
                    "pytest_passed": False,
                    "last_errors": guardrails.errors,
                    "test_output": last_test_out,
                }
                self.results.append(result)

        return
