class _Session:
    def query_model(self, model_name: str, filters: dict | None = None) -> list[dict]:
        return [{"id": 1, "model": model_name, "filters": filters or {}}]

def get_db_session() -> _Session:
    return _Session()
