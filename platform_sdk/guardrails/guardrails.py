from collections.abc import Iterable
from pathlib import Path

from platform_sdk.guardrails.checks import WORKSPACE, Check, CheckPipeline, Issue


class Guardrails:
    def __init__(
        self,
        config_root: Path | None = None,
        checks: Iterable[Check] | None = None,
        pipeline: CheckPipeline | None = None,
    ):
        self.config_root = Path(config_root) if config_root else WORKSPACE
        self.pipeline = pipeline or CheckPipeline(checks=checks, config_root=self.config_root)
        self.issues: list[Issue] = []

    def register(self, check: Check) -> None:
        self.pipeline.register(check)

    def run(self, code_path: Path) -> list[Issue]:
        self.issues = self.pipeline.run(code_path)
        return self.issues
