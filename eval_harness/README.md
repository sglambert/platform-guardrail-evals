# eval_harness

Small local package that runs the code-generation evals for this repo.

## Files

- `eval_runner.py` — Runs the eval loop: ask the model, check the code, run tests, and retry with feedback.
- `model_client.py` — Talks to the local model API and returns the model's reply.
- `code_extractor.py` — Pulls Python code out of the model's reply.
- `test_runner.py` — Runs pytest on the generated code.
- `logger.py` — Saves each turn as a JSON line in the log file.
- `tasks.py` — Loads task config and builds the task list.
- `.env.example` — Example task config. Copy to `.env` and edit as needed.

## Run

From the project root:

```sh
python3 main.py
```

`main.py` creates an `EvalRunner` instance and calls `run()`. Generated code is written to `tmp/solution.py`.

## Logs

Each turn is appended as a JSON line to `tmp/eval_log.jsonl` (with a timestamp). The file is appended across runs, so you can see where each attempt failed.
