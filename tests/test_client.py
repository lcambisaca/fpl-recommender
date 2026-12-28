from unittest.mock import Mock, patch

import pytest
import requests

from fpl.ingestion.client import fetch_data


def test_fetch_data_success():
    fake_url = "https://example.com"
    expected_data = {"players": ["Salah", "Haaland"]}

    fake_response = Mock()
    fake_response.json.return_value = expected_data

    with patch("fpl.ingestion.client.requests.get") as mock_get:
        # requests.get will return the fake_response when called
        mock_get.return_value = fake_response

        result = fetch_data(fake_url, timeout=15)
        assert result == expected_data
        mock_get.assert_called_once_with(fake_url, timeout=15)

    fake_response.raise_for_status.assert_called_once()


def test_fetch_data_timeout():
    fake_url = "https://example.com"
    expected_data = {"players": ["Salah", "Haaland"]}

    fake_response = Mock()
    fake_response.json.return_value = expected_data

    with (
        patch("fpl.ingestion.client.requests.get") as mock_get,
        patch("fpl.ingestion.client.time.sleep") as mock_sleep,
    ):
        mock_get.side_effect = [
            requests.exceptions.Timeout(),
            fake_response
        ]

        result = fetch_data(fake_url, timeout=15)

        assert result == expected_data
        assert mock_get.call_count == 2
        mock_sleep.assert_called_once_with(1)
        fake_response.raise_for_status.assert_called_once()


def test_fetch_data_stops_after_two_timeouts():
    url = "https://example.com"
    with (
        patch("fpl.ingestion.client.requests.get") as mock_get,
        patch("fpl.ingestion.client.time.sleep") as mock_sleep,
    ):
        mock_get.side_effect = [
            requests.exceptions.Timeout("first attempt"),
            requests.exceptions.Timeout("second attempt"),
        ]
        with pytest.raises(requests.exceptions.Timeout, match="second attempt"):
            fetch_data(url)

        assert mock_get.call_count == 2
        mock_sleep.assert_called_once_with(1)


@pytest.mark.parametrize("status", [404, 200], ids=["not_found", "invalid_json"])
def test_fetch_data_does_not_retry_response_errors(status):
    url = "https://example.com"
    response = requests.Response()
    response.status_code = status
    response.url = url
    response._content = b"invalid JSON"
    expected_error = (
        requests.exceptions.HTTPError if status == 404 else requests.exceptions.JSONDecodeError
    )

    with (
        patch("fpl.ingestion.client.requests.get", return_value=response) as mock_get,
        patch("fpl.ingestion.client.time.sleep") as mock_sleep,
    ):
        with pytest.raises(expected_error):
            fetch_data(url, timeout=4)

        mock_get.assert_called_once_with(url, timeout=4)
        mock_sleep.assert_not_called()
