class PlatformClient:
    def get(self, endpoint: str, timeout: int = 5) -> dict:
        return {"status": "ok", "endpoint": endpoint, "data": [{"id": 1, "active": True}]}
