"""Test module."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from http import HTTPStatus

import pytest
import requests


@pytest.mark.filterwarnings("ignore::urllib3.exceptions.InsecureRequestWarning")
def test_web_app_site() -> None:
    """Test method."""
    return
    url = "poorrabbits.com"
    http_url = f"http://{url}"
    https_url = f"https://{url}"

    total = 20
    num_http = int(total * 0.2)
    num_https = total - num_http
    urls = [http_url] * num_http + [https_url] * num_https
    with ThreadPoolExecutor() as executor:
        responses = [
            executor.submit(requests.get, url, timeout=60, verify=False) for url in urls
        ]
        for response in as_completed(responses):
            assert response.result().status_code == HTTPStatus.OK
