
import time
import requests


def fetch_all(url, limit=100):
    """Fetch all records using offset-based pagination."""
    results = []
    offset = 0

    while True:
        response = requests.get(
            url,
            params={"limit": limit, "offset": offset},
            timeout=15
        )
        response.raise_for_status()

        data = response.json()
        if not data:
            break

        results.extend(data)
        offset += limit

        if len(data) < limit:
            break

    return results


def get_access_token(token_url, client_id, client_secret):
    response = requests.post(
        token_url,
        data={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret
        },
        timeout=15
    )
    response.raise_for_status()
    return response.json()["access_token"]


def request_with_refresh(
    url, token_url, client_id, client_secret
):
    token = get_access_token(
        token_url, client_id, client_secret
    )

    response = requests.get(
        url,
        headers={"Authorization": f"Bearer {token}"},
        timeout=15
    )

    if response.status_code == 401:
        token = get_access_token(
            token_url, client_id, client_secret
        )
        response = requests.get(
            url,
            headers={"Authorization": f"Bearer {token}"},
            timeout=15
        )

    response.raise_for_status()
    return response


def handle_rate_limit(response):
    remaining = response.headers.get("X-RateLimit-Remaining")

    if remaining is not None and int(remaining) == 0:
        reset_after = int(
            response.headers.get("Retry-After", "1")
        )
        time.sleep(reset_after)

    return response
