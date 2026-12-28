"""HTTP client for the FPL bootstrap snapshot."""

import time

import requests


def fetch_data(url: str, timeout: float = 15) -> dict:
    """Return the decoded FPL snapshot or raise if the request fails."""

    for i in range(2):
        try:
            response = requests.get(url, timeout=timeout)

            response.raise_for_status()
            return response.json()

        except requests.exceptions.Timeout:
            if i == 1:
                raise
            time.sleep(1)
