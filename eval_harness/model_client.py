import json
import urllib.request


class ChatModelClient:
    """Calls the chat model and returns its reply text."""

    def __init__(
        self,
        api_url: str,
        model_name: str,
        temperature: float = 0.0,
        timeout: int = 1200,
    ):
        self.api_url = api_url
        self.model_name = model_name
        self.temperature = temperature
        self.timeout = timeout
        self.raw_response = None

    def run(self, messages: list[dict]) -> str:
        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": 4096,
            "enable_thinking": False,
            "chat_template_kwargs": {"enable_thinking": False},
        }
        req = urllib.request.Request(
            self.api_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
            self.raw_response = raw
            msg = raw["choices"][0]["message"]
            content = msg.get("content") or ""
            if not content.strip():
                content = msg.get("reasoning_content") or msg.get("reasoning") or ""
            return content
