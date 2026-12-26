import os
import subprocess
from pathlib import Path


class PytestRunner:
    """Runs pytest for generated code and returns pass/fail plus output."""

    def __init__(self, workspace: Path):
        self.workspace = Path(workspace)

    def run(self, code_path: Path, test_code: str) -> tuple[bool, str]:
        code_path = Path(code_path)
        tmp_dir = code_path.parent
        (tmp_dir / "test_solution.py").write_text(test_code)
        env = os.environ.copy()
        env["PYTHONPATH"] = f"{self.workspace}:{tmp_dir}"
        res = subprocess.run(
            ["pytest", "-q", str(tmp_dir / "test_solution.py")],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        return res.returncode == 0, (res.stdout + res.stderr).strip()
