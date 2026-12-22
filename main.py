from evals import Evals
from tasks import TASKS

API_URL = "http://localhost:1234/v1/chat/completions"
MODEL_NAME = "qwen3.5-9b-mlx"
MAX_TURNS = 5


if __name__ == "__main__":
    evals = Evals(TASKS, API_URL, MODEL_NAME, max_turns=MAX_TURNS)
    evals.run()
