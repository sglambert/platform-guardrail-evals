from pathlib import Path

from eval_harness.eval_runner import EvalRunner
from eval_harness.tasks import get_tasks

API_URL = "http://localhost:1234/v1/chat/completions"
MODEL_NAME = "qwen3.5-9b-mlx"
MAX_TURNS = 5
WORKSPACE = Path(__file__).resolve().parent


if __name__ == "__main__":
    evals = EvalRunner(get_tasks(), API_URL, MODEL_NAME, max_turns=MAX_TURNS, workspace=WORKSPACE)
    evals.run()
