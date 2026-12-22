
from solution import get_active_user_ids

def test_get_active_user_ids():
    assert get_active_user_ids("https://api.internal") == [1]
