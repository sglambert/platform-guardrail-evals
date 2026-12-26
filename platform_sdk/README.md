# platform-sdk

Small Python SDK used by platform code. It also ships default guardrail configs (Ruff + Semgrep).

## Layout

- `guardrails/` — the real check pipeline (`Check`, `RuffCheck`, `SemgrepCheck`, `CheckPipeline`, `Guardrails`, formatting) and packaged default rules in `guardrails/rules/`.
- `capabilities/` — lightweight stand-ins (`PlatformClient`, `get_db_session`) for the eval tasks, not real platform clients.
- `cli.py` — `platform-sdk init` for installing rules and the pre-commit hook.

## Install

```sh
pip install -e .
```

## Set up rules in your project

From your project root:

```sh
platform-sdk init
```

This creates `ruff.toml` and `semgrep.yaml` in the current folder and installs a `.git/hooks/pre-commit` hook (when inside a git repo) that runs ruff/semgrep on staged Python files. If a file already exists, it is left alone. Use `--force` to replace them, or `--no-hook` to skip the hook.

The copied files are yours to edit. The hook is local (not committed) and can be bypassed with `git commit --no-verify`; run the same checks in CI as the real gate.

## Use the SDK

```python
from platform_sdk.capabilities.http import PlatformClient

client = PlatformClient()
data = client.get("/users")
```

These are eval stand-ins, not real HTTP/DB clients. Use them instead of raw `requests`/`urllib`/`sqlite3` calls so code passes the platform checks.

## Guardrails

```python
from pathlib import Path

from platform_sdk.guardrails import Check, Guardrails, format_feedback, format_issue

g = Guardrails()  # uses ./ruff.toml and ./semgrep.yaml, falls back to packaged defaults


class MyCheck(Check):
    def run(self, code_path: Path) -> list[dict]:
        return []


g.register(MyCheck())
issues = g.run(Path("tmp/solution.py"))
print([format_issue(i) for i in issues])
print(format_feedback(issues))
```
