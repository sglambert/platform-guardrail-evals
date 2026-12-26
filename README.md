# platform-guardrail-evals

Small eval harness for testing whether an LLM can write code that follows platform rules.

## What's here

- `platform_sdk/` — installable SDK package with the real guardrail check pipeline and default lint rules (`guardrails/`), plus eval stand-ins for HTTP/DB (`capabilities/`).
- `eval_harness/` — local package for the eval loop (`eval_runner.py`, `model_client.py`, `code_extractor.py`, `test_runner.py`, `logger.py`, `tasks.py`).
- `main.py` — thin entrypoint that runs the eval harness.
- `ruff.toml` / `semgrep.yaml` — editable project rule config (seeded from the SDK defaults).
- `tmp/` — sandbox where generated `solution.py` is written (ignored by git). Per-turn logs are appended to `tmp/eval_log.jsonl`.

## Setup

```sh
python3 -m venv .venv
source .venv/bin/activate.fish # fish shell
python3 -m pip install -e ".[dev]"
```

This installs the SDK and the lint and testing tools (`ruff`, `semgrep`, `pytest`).

## Add the default rules to a project

```sh
platform-sdk init
```

This writes `ruff.toml` and `semgrep.yaml` to the current folder and installs a local `.git/hooks/pre-commit` that runs ruff/semgrep on staged Python files. Existing files are kept unless you pass `--force`. Use `--no-hook` to skip the hook.

You can edit these files to change or relax rules for your project. The hook is local/bypassable (`--no-verify`), so enforce the same checks in CI.

## Run the eval

```sh
python3 main.py
```

The script writes the model's code to `tmp/solution.py`, runs guardrails, then runs tests if guardrails pass.
