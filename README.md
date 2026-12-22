# platform-guardrail-evals

Small eval harness for testing whether an LLM can write code that follows platform rules.

## What's here

- `platform_sdk/` — the platform SDK (HTTP/DB helpers) plus default lint rules.
- `main.py` — runs a coding task, checks the result with guardrails, and gives feedback back to the model.
- `guardrails.py` — runs Ruff and Semgrep against generated code.
- `chat.py` — small client for calling the local model API.
- `tasks.py` — eval tasks/prompts.
- `helpers.py` — helper to extract Python code from model output.
- `evals.py` — `Evals` class that runs the eval loop.
- `tmp/` — sandbox where generated `solution.py` is written (ignored by git).

## Setup

```sh
python3 -m pip install -e ".[dev]"
```

This installs the SDK and the lint tools (`ruff`, `semgrep`, `pytest`).

## Add the default rules to a project

```sh
platform-sdk init
```

This writes `ruff.toml` and `semgrep.yaml` to the current folder. Existing files are kept unless you pass `--force`.

You can edit these files to change or relax rules for your project.

## Run the eval

```sh
python3 main.py
```

The script writes the model's code to `tmp/solution.py`, runs guardrails, then runs tests if guardrails pass.
