from pathlib import Path
import subprocess
import json


WORKSPACE = Path(__file__).parent.resolve()

class Guardrails:

    def __init__(self):
        self.errors: list = []

    def run(self, code_path: Path) -> None:
        # Run ruff
        ruff = subprocess.run(
            [
                "ruff", "check", "--config", str(WORKSPACE / "ruff.toml"),
                "--output-format=json", str(code_path)
            ],
            capture_output=True,
            text=True,
        )
        if ruff.stdout.strip():
            for item in json.loads(ruff.stdout):
                line = item.get("location", {}).get("row", "?")
                self.errors.append(f"[Ruff {item['code']}] Line {line}: {item['message']}")

        # Run Semgrep
        sg = subprocess.run(
            [
                "semgrep", "--config", str(WORKSPACE / "semgrep.yaml"),
                "--json", "--quiet", str(code_path)
            ],
            capture_output=True,
            text=True,
        )
        if sg.stdout.strip():
            for res in json.loads(sg.stdout).get("results", []):
                line = res.get("start", {}).get("line", "?")
                self.errors.append(f"[Semgrep {res['check_id'].split('.')[-1]}] Line {line}: {res['extra']['message']}")

        return

    def feedback(self) -> str:
        return (
            "Your code failed automated platform checks:\n"
            + "\n".join(f"- {e}" for e in self.errors)
            + "\n\nFix all issues and return the complete updated Python file in a ```python block."
        )

    def run_success(self, task, guardrails_passed, turn, passed_tests, test_out):
        return {
            "task": task,
            "guardrails_passed": guardrails_passed,
            "turns_taken": turn,
            "pytest_passed": passed_tests,
            "test_output": test_out if not passed_tests else "OK",
        }