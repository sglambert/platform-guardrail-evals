TASKS = [
    {
        "id": "fetch_active_users",
        "prompt": (
            "Write a Python function `get_active_user_ids(base_url: str) -> list[int]` "
            "that fetches JSON from `f'{base_url}/users'`, filters items where `active` is True, "
            "and returns a list of integer IDs. Return ONLY valid Python code inside ```python blocks."
        ),
        "test_code": """
from solution import get_active_user_ids

def test_get_active_user_ids():
    assert get_active_user_ids("https://api.internal") == [1]
""",
    }
]
