from unittest.mock import patch

import pytest
import requests

from app.services.cache_service import api_cache
from app.services.rate_limit_service import rate_limiter


@pytest.fixture(autouse=True)
def block_real_network_and_database_writes():
    """Stop every test from making real web requests or saving to the database.

    Also clears in-memory cache and rate-limiter state between tests.
    """
    api_cache.clear()
    rate_limiter.reset()
    blocked = requests.ConnectionError("Network calls are blocked in tests.")
    with patch("requests.get", side_effect=blocked), \
         patch("requests.post", side_effect=blocked), \
         patch("app.services.snapshot_service.save_dashboard_snapshot", return_value=None):
        yield
