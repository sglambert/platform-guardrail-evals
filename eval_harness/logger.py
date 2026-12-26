import json
from pathlib import Path


class JsonlRunLogger:
    """Appends one event as a JSON line to the log file."""

    def __init__(self, log_path: Path | str):
        self.log_path = Path(log_path)

    def run(self, event: dict) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")
