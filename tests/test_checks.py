import json
from pathlib import Path
from types import SimpleNamespace

from platform_sdk.guardrails import (
    Check,
    CheckPipeline,
    Guardrails,
    RuffCheck,
    SemgrepCheck,
)
from platform_sdk.guardrails.checks import _packaged_rules_dir, _resolve_config


def test_resolve_config_prefers_project_then_packaged(tmp_path):
    (tmp_path / "ruff.toml").write_text("[lint]\n")
    assert _resolve_config("ruff.toml", tmp_path) == tmp_path / "ruff.toml"
    assert _resolve_config("semgrep.yaml", tmp_path) == _packaged_rules_dir() / "semgrep.yaml"
    assert _resolve_config("mypy.ini", tmp_path) == tmp_path / "mypy.ini"


def test_ruff_check_parses_json_and_preserves_command(monkeypatch, tmp_path):
    payload = json.dumps([
        {"code": "F401", "message": "unused import", "location": {"row": 3}},
        {"code": "E501", "message": "line too long"},
    ])
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append((cmd, kwargs))
        return SimpleNamespace(stdout=payload)

    monkeypatch.setattr("platform_sdk.guardrails.checks.subprocess.run", fake_run)
    code_path = tmp_path / "solution.py"
    config = _packaged_rules_dir() / "ruff.toml"
    issues = RuffCheck(tmp_path).run(code_path)

    assert calls == [(
        ["ruff", "check", "--config", str(config), "--output-format=json", str(code_path)],
        {"capture_output": True, "text": True, "check": False},
    )]
    assert issues == [
        {"tool": "Ruff", "code": "F401", "line": 3, "message": "unused import"},
        {"tool": "Ruff", "code": "E501", "line": "?", "message": "line too long"},
    ]


def test_ruff_check_empty_stdout(monkeypatch, tmp_path):
    monkeypatch.setattr(
        "platform_sdk.guardrails.checks.subprocess.run",
        lambda cmd, **kwargs: SimpleNamespace(stdout="  \n"),
    )
    assert RuffCheck(tmp_path).run(tmp_path / "solution.py") == []


def test_semgrep_check_parses_json_and_preserves_command(monkeypatch, tmp_path):
    payload = json.dumps({"results": [
        {
            "check_id": "rules.python.no-raw-sql-strings",
            "start": {"line": 7},
            "extra": {"message": "raw sql"},
        },
        {"check_id": "no-linter-suppressions", "extra": {"message": "noqa"}},
    ]})
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append((cmd, kwargs))
        return SimpleNamespace(stdout=payload)

    monkeypatch.setattr("platform_sdk.guardrails.checks.subprocess.run", fake_run)
    code_path = tmp_path / "solution.py"
    config = _packaged_rules_dir() / "semgrep.yaml"
    issues = SemgrepCheck(tmp_path).run(code_path)

    assert calls == [(
        ["semgrep", "--config", str(config), "--json", "--quiet", str(code_path)],
        {"capture_output": True, "text": True, "check": False},
    )]
    assert issues == [
        {"tool": "Semgrep", "code": "no-raw-sql-strings", "line": 7, "message": "raw sql"},
        {"tool": "Semgrep", "code": "no-linter-suppressions", "line": "?", "message": "noqa"},
    ]


def test_semgrep_check_no_results(monkeypatch, tmp_path):
    monkeypatch.setattr(
        "platform_sdk.guardrails.checks.subprocess.run",
        lambda cmd, **kwargs: SimpleNamespace(stdout=json.dumps({"errors": []})),
    )
    assert SemgrepCheck(tmp_path).run(tmp_path / "solution.py") == []


class CustomCheck(Check):
    def run(self, code_path: Path) -> list[dict]:
        return [{"tool": "Custom", "code": "X001", "line": 1, "message": "bad"}]


def test_pipeline_defaults_and_registration():
    pipeline = CheckPipeline(config_root=Path("/tmp/unused"))
    assert [type(check) for check in pipeline.checks] == [RuffCheck, SemgrepCheck]

    custom = CustomCheck()
    pipeline.register(custom)
    assert pipeline.checks[-1] is custom


def test_guardrails_runs_registered_checks(tmp_path):
    guardrails = Guardrails(config_root=tmp_path, checks=[])
    assert not hasattr(guardrails, "errors")
    assert not hasattr(guardrails, "feedback")
    assert not hasattr(guardrails, "run_success")

    guardrails.register(CustomCheck())
    issues = guardrails.run(tmp_path / "solution.py")

    assert issues == [{"tool": "Custom", "code": "X001", "line": 1, "message": "bad"}]
    assert guardrails.issues == issues
