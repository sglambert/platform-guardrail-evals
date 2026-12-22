from pathlib import Path

from eval_harness.evals import Evals
from eval_harness.tasks import TASKS

API_URL = "http://localhost:1234/v1/chat/completions"
MODEL_NAME = "qwen3.5-9b-mlx"
MAX_TURNS = 5
WORKSPACE = Path(__file__).resolve().parent


if __name__ == "__main__":
    evals = Evals(TASKS, API_URL, MODEL_NAME, max_turns=MAX_TURNS, workspace=WORKSPACE)
    evals.run()
