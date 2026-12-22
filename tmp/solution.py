from platform_sdk.http import PlatformClient


def get_active_user_ids(base_url: str) -> list[int]:
    client = PlatformClient()
    url = f'{base_url}/users'
    response = client._request('GET', url)
    response.raise_for_status()
    data = response.json()

    active_ids = []
    for user in data:
        if user.get('active') is True:
            active_ids.append(user['id'])

    return active_ids