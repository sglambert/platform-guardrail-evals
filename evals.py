import tempfile
from pathlib import Path
from chat import Chat

class Evals:

    def __init__(self, messages):
        self.messages: list[dict] = messages

    def run(self):
        for turn in range(1, MAX_TURNS + 1):

            assistant_msg = chat_completion(self.messages, temperature=0.0)

            self.messages.append({"role": "assistant", "content": assistant_msg})

            code = extract_code(assistant_msg)
            code_path.write_text(code)

            guardrail_errors = Guardrails(code_path)
            if not guardrail_errors:
                passed_tests, test_out = run_pytest(tmp_dir, task["test_code"])
                return {
                    "task": task["id"],
                    "guardrails_passed": True,
                    "turns_taken": turn,
                    "pytest_passed": passed_tests,
                    "test_output": test_out if not passed_tests else "OK",
                }

            feedback = (
                "Your code failed automated platform checks:\n"
                + "\n".join(f"- {e}" for e in guardrail_errors)
                + "\n\nFix all issues and return the complete updated Python file in a ```python block."
            )
            messages.append({"role": "user", "content": feedback})

        return {
            "task": task["id"],
            "guardrails_passed": False,
            "turns_taken": MAX_TURNS,
            "pytest_passed": False,
            "last_errors": guardrail_errors,
        }





def evaluate_task(task: dict) -> dict:

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        code_path = tmp_dir / "solution.py"

        for turn in range(1, MAX_TURNS + 1):

            assistant_msg = chat_completion(messages, temperature=0.0)

            messages.append({"role": "assistant", "content": assistant_msg})

            code = extract_code(assistant_msg)
            code_path.write_text(code)

            guardrail_errors = Guardrails(code_path)
            if not guardrail_errors:
                passed_tests, test_out = run_pytest(tmp_dir, task["test_code"])
                return {
                    "task": task["id"],
                    "guardrails_passed": True,
                    "turns_taken": turn,
                    "pytest_passed": passed_tests,
                    "test_output": test_out if not passed_tests else "OK",
                }

            feedback = (
                "Your code failed automated platform checks:\n"
                + "\n".join(f"- {e}" for e in guardrail_errors)
                + "\n\nFix all issues and return the complete updated Python file in a ```python block."
            )
            messages.append({"role": "user", "content": feedback})

        return {
            "task": task["id"],
            "guardrails_passed": False,
            "turns_taken": MAX_TURNS,
            "pytest_passed": False,
            "last_errors": guardrail_errors,
        }
