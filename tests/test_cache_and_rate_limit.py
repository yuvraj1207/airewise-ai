from unittest.mock import MagicMock, patch

from app import create_app
from app.services.cache_service import TTLCache
from app.services.open_meteo_service import fetch_hourly_air_quality
from app.services.rate_limit_service import RateLimiter


def test_ttl_cache_stores_and_expires():
    cache = TTLCache()
    cache.set("k", "v", ttl_seconds=60)
    assert cache.get("k") == "v"

    cache.set("expired", "old", ttl_seconds=0)
    assert cache.get("expired") is None


def test_open_meteo_service_caches_results():
    payload = {
        "hourly": {
            "time": ["2026-11-26T10:00"],
            "pm2_5": [50.0],
            "pm10": [80.0],
            "nitrogen_dioxide": [20.0],
            "ozone": [30.0],
            "sulphur_dioxide": [10.0],
            "carbon_monoxide": [400.0],
        }
    }
    mock_resp = MagicMock()
    mock_resp.json.return_value = payload
    mock_resp.raise_for_status.return_value = None

    with patch("app.services.open_meteo_service.requests.get", return_value=mock_resp) as mock_get:
        first = fetch_hourly_air_quality(28.61, 77.23)
        second = fetch_hourly_air_quality(28.61, 77.23)

    assert len(first) == 1
    assert first == second
    assert mock_get.call_count == 1


def test_rate_limiter_enforces_limit():
    limiter = RateLimiter()
    assert limiter.is_allowed("ip1", max_requests=2, window_seconds=60) is True
    assert limiter.is_allowed("ip1", max_requests=2, window_seconds=60) is True
    assert limiter.is_allowed("ip1", max_requests=2, window_seconds=60) is False
    assert limiter.is_allowed("ip2", max_requests=2, window_seconds=60) is True


def test_assistant_rate_limit_returns_429_when_enabled():
    app = create_app(
        test_config={
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "TESTING": True,
            "RATE_LIMIT_ENABLED": True,
            "RATE_LIMIT_ASSISTANT_PER_MIN": 1,
        }
    )
    with app.test_client() as client:
        first = client.post("/assistant", data={"question": "Hi", "lat": "bad", "lon": "bad"})
        second = client.post("/assistant", data={"question": "Hi", "lat": "bad", "lon": "bad"})

    assert first.status_code == 200
    assert second.status_code == 429
    assert b"too many requests" in second.data
