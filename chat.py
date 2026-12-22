import json
import urllib.request
import re

class Chat:

    def __init__(
            self,
            api_url,
            model_name: str,
            messages: list[dict],
            temperature: float = 0.0,
            timeout: int = 120
        ):

        self.api_url = api_url
        self.model_name = model_name
        self.messages = messages
        self.temperature = temperature
        self.timeout = timeout
        self.response = None

    def run(self) -> str:
        payload = {
            "model": self.model_name,
            "messages": self.messages,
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
            self.response = content
            return
