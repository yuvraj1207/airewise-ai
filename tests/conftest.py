from unittest.mock import patch

import pytest
import requests


@pytest.fixture(autouse=True)
def block_real_network_calls():
    """Stop every test from making real web requests.

    Tests that need a reply mock the function they use. Anything that slips through
    fails with a connection error, which the app already handles with its fallback.
    """
    blocked = requests.ConnectionError("Network calls are blocked in tests.")
    with patch("requests.get", side_effect=blocked), patch("requests.post", side_effect=blocked):
        yield