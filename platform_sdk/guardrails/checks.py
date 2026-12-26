import json
import subprocess
from collections.abc import Iterable
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent.parent

Issue = dict[str, str | int]


def _packaged_rules_dir() -> Path:
    return Path(__file__).resolve().parent / "rules"


def _resolve_config(name: str, config_root: Path) -> Path:
    candidate = config_root / name
    if candidate.exists():
        return candidate
    packaged = _packaged_rules_dir() / name
    if packaged.exists():
        return packaged
    return candidate


class Check:
    def run(self, code_path: Path) -> list[Issue]:
        raise NotImplementedError


class RuffCheck(Check):
    def __init__(self, config_root: Path | None = None):
        self.config_root = Path(config_root) if config_root else WORKSPACE

    def run(self, code_path: Path) -> list[Issue]:
        ruff_config = _resolve_config("ruff.toml", self.config_root)
        ruff = subprocess.run(
            [
                "ruff", "check", "--config", str(ruff_config),
                "--output-format=json", str(code_path)
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        issues: list[Issue] = []
        if ruff.stdout.strip():
            for item in json.loads(ruff.stdout):
                issues.append({
                    "tool": "Ruff",
                    "code": item["code"],
                    "line": item.get("location", {}).get("row", "?"),
                    "message": item["message"],
                })
        return issues


class SemgrepCheck(Check):
    def __init__(self, config_root: Path | None = None):
        self.config_root = Path(config_root) if config_root else WORKSPACE

    def run(self, code_path: Path) -> list[Issue]:
        semgrep_config = _resolve_config("semgrep.yaml", self.config_root)
        sg = subprocess.run(
            [
                "semgrep", "--config", str(semgrep_config),
                "--json", "--quiet", str(code_path)
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        issues: list[Issue] = []
        if sg.stdout.strip():
            for res in json.loads(sg.stdout).get("results", []):
                issues.append({
                    "tool": "Semgrep",
                    "code": res["check_id"].split(".")[-1],
                    "line": res.get("start", {}).get("line", "?"),
                    "message": res["extra"]["message"],
                })
        return issues


class CheckPipeline:
    def __init__(self, checks: Iterable[Check] | None = None, config_root: Path | None = None):
        if checks is None:
            root = Path(config_root) if config_root else WORKSPACE
            checks = [RuffCheck(root), SemgrepCheck(root)]
        self.checks: list[Check] = list(checks)

    def register(self, check: Check) -> None:
        self.checks.append(check)

    def run(self, code_path: Path) -> list[Issue]:
        issues: list[Issue] = []
        for check in self.checks:
            issues.extend(check.run(code_path))
        return issues
