import re


class MarkdownCodeExtractor:
    """Pulls Python code out of a model response."""

    def run(self, text: str) -> str:
        match = re.search(r"```python\s*(.*?)```", text, re.DOTALL)
        return match.group(1).strip() if match else text.strip()
