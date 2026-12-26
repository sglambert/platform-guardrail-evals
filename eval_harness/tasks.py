import json
import os
from pathlib import Path


def load_task_config(env_path: Path | None = None) -> list[dict]:
    path = env_path or Path(__file__).resolve().parent / ".env"
    raw = os.environ.get("TASKS_JSON")
    if not raw and path.exists():
        for line in path.read_text().splitlines():
            if line.startswith("TASKS_JSON="):
                raw = line.split("=", 1)[1]
                break
    if not raw:
        raise ValueError("TASKS_JSON is missing. Add it to eval_harness/.env (see eval_harness/.env.example).")
    return json.loads(raw)


def get_tasks(env_path: Path | None = None) -> list[dict]:
    tasks = []
    for task in load_task_config(env_path):
        tasks.append(
            {
                "id": task["id"],
                "prompt": task["prompt"],
                "test_code": task["test_code"],
            }
        )
    return tasks
