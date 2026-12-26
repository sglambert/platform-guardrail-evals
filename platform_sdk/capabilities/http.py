class PlatformClient:
    def get(self, endpoint: str, timeout: int = 5) -> list[dict]:
        return [{"id": 1, "active": True}]
