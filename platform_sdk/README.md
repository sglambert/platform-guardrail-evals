# platform-sdk

Small Python SDK used by platform code. It also ships default guardrail configs (Ruff + Semgrep).

## Install

```sh
pip install -e .
```

## Set up rules in your project

From your project root:

```sh
platform-sdk init
```

This creates `ruff.toml` and `semgrep.yaml` in the current folder. If a file already exists, it is left alone. Use `--force` to replace them.

The copied files are yours to edit.

## Use the SDK

```python
from platform_sdk.http import PlatformClient

client = PlatformClient()
data = client.get("/users")
```

Use the SDK instead of raw `requests`/`urllib` calls so code passes the platform checks.

## Guardrails

```python
from platform_sdk.guardrails import Guardrails

g = Guardrails()  # uses ./ruff.toml and ./semgrep.yaml, falls back to packaged defaults
g.run(Path("tmp/solution.py"))
print(g.errors)
```
