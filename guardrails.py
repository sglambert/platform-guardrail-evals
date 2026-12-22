from pathlib import Path
import subprocess
import json


WORKSPACE = Path(__file__).parent.resolve()


def _packaged_rules_dir() -> Path:
    try:
        import platform_sdk

        return Path(platform_sdk.__file__).resolve().parent / "rules"
    except Exception:
        return Path(__file__).resolve().parent / "platform_sdk" / "rules"


def _resolve_config(name: str, config_root: Path) -> Path:
    candidate = config_root / name
    if candidate.exists():
        return candidate
    packaged = _packaged_rules_dir() / name
    if packaged.exists():
        return packaged
    return candidate


class Guardrails:

    def __init__(self, config_root: Path | None = None):
        self.errors: list = []
        self.config_root = Path(config_root) if config_root else WORKSPACE

    def run(self, code_path: Path) -> None:
        ruff_config = _resolve_config("ruff.toml", self.config_root)
        ruff = subprocess.run(
            [
                "ruff", "check", "--config", str(ruff_config),
                "--output-format=json", str(code_path)
            ],
            capture_output=True,
            text=True,
        )
        if ruff.stdout.strip():
            for item in json.loads(ruff.stdout):
                line = item.get("location", {}).get("row", "?")
                self.errors.append(f"[Ruff {item['code']}] Line {line}: {item['message']}")

        semgrep_config = _resolve_config("semgrep.yaml", self.config_root)
        sg = subprocess.run(
            [
                "semgrep", "--config", str(semgrep_config),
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
