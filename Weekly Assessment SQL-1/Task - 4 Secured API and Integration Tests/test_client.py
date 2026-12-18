
import requests
from unittest.mock import Mock, patch

from client import (
    fetch_all,
    request_with_refresh,
    handle_rate_limit
)


@patch("client.requests.get")
def test_fetch_all_pagination(mock_get):
    first = Mock()
    first.json.return_value = [{"id": 1}, {"id": 2}]
    first.raise_for_status.return_value = None

    second = Mock()
    second.json.return_value = [{"id": 3}]
    second.raise_for_status.return_value = None

    mock_get.side_effect = [first, second]

    result = fetch_all("https://example.com/items", limit=2)

    assert len(result) == 3
    assert result[0]["id"] == 1
    assert result[2]["id"] == 3
    assert mock_get.call_count == 2


@patch("client.requests.get")
@patch("client.get_access_token")
def test_token_refresh(mock_token, mock_get):
    mock_token.side_effect = ["old-token", "new-token"]

    unauthorized = Mock()
    unauthorized.status_code = 401

    success = Mock()
    success.status_code = 200
    success.raise_for_status.return_value = None

    mock_get.side_effect = [unauthorized, success]

    response = request_with_refresh(
        "https://example.com/data",
        "https://example.com/token",
        "test-client",
        "test-secret"
    )

    assert response.status_code == 200
    assert mock_token.call_count == 2
    assert mock_get.call_count == 2


@patch("client.time.sleep")
def test_rate_limit_wait(mock_sleep):
    response = Mock()
    response.headers = {
        "X-RateLimit-Remaining": "0",
        "Retry-After": "3"
    }

    result = handle_rate_limit(response)

    mock_sleep.assert_called_once_with(3)
    assert result is response


@patch("client.time.sleep")
def test_no_rate_limit_wait(mock_sleep):
    response = Mock()
    response.headers = {
        "X-RateLimit-Remaining": "5"
    }

    handle_rate_limit(response)

    mock_sleep.assert_not_called()
