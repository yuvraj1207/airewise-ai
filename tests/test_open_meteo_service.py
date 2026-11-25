from datetime import datetime
from unittest.mock import Mock, patch

import pytest
import requests

from app.services.open_meteo_service import OpenMeteoError, fetch_hourly_air_quality

# A small fake response shaped like Open-Meteo's real answer.
FAKE_RESPONSE = {
    "hourly": {
        "time": ["2026-11-25T00:00", "2026-11-25T01:00"],
        "pm2_5": [40.5, 42.0],
        "pm10": [80.0, None],
        "nitrogen_dioxide": [20.0, 21.0],
        "ozone": [30.0, 31.0],
        "sulphur_dioxide": [5.0, 5.5],
        "carbon_monoxide": [300.0, 310.0],
    }
}

# The name of the function we patch: requests.get, as used inside our service.
REQUESTS_GET = "app.services.open_meteo_service.requests.get"


def make_mock_response(json_data):
    """Build a fake HTTP response that returns json_data."""
    response = Mock()
    response.json.return_value = json_data
    response.raise_for_status.return_value = None
    return response


def test_maps_hourly_values_to_dto():
    with patch(REQUESTS_GET, return_value=make_mock_response(FAKE_RESPONSE)):
        readings = fetch_hourly_air_quality(28.6, 77.2)

    assert len(readings) == 2
    first = readings[0]
    assert first.observed_at == datetime(2026, 11, 25, 0, 0)
    assert first.pm2_5 == 40.5
    assert first.no2 == 20.0
    assert first.co == 300.0
    # A missing value stays None instead of crashing.
    assert readings[1].pm10 is None


def test_network_error_gives_friendly_message():
    with patch(REQUESTS_GET, side_effect=requests.ConnectionError("no internet")):
        with pytest.raises(OpenMeteoError, match="Could not get air-quality data"):
            fetch_hourly_air_quality(28.6, 77.2)


def test_missing_hourly_data_raises_error():
    with patch(REQUESTS_GET, return_value=make_mock_response({})):
        with pytest.raises(OpenMeteoError, match="no hourly data"):
            fetch_hourly_air_quality(28.6, 77.2)