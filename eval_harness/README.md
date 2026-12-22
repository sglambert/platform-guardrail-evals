# eval_harness

Local package that runs the code-generation evals for this repo.

## Files

- `evals.py` — `Evals` class: runs tasks, calls the model, applies guardrails, and feeds failures back for retry.
- `chat.py` — small client for the local model chat API.
- `tasks.py` — eval task definitions and test cases.
- `helpers.py` — extracts Python code from model responses.

## Run

From the project root:

```sh
python3 main.py
```

`main.py` creates an `Evals` instance and calls `run()`. Generated code is written to `tmp/solution.py`.

## Logs

Each turn is appended as a JSON line to `tmp/eval_log.jsonl` (with a timestamp). The file is appended across runs, so you can see where each attempt failed.
