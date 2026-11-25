from unittest.mock import Mock, patch

import pytest
import requests

from app.services.geocoding_service import GeocodingError, find_city

REQUESTS_GET = "app.services.geocoding_service.requests.get"


def make_mock_response(json_data):
    """Build a fake HTTP response that returns json_data."""
    response = Mock()
    response.json.return_value = json_data
    response.raise_for_status.return_value = None
    return response


def test_returns_the_first_match():
    fake = {
        "results": [
            {"name": "New Delhi", "country": "India", "latitude": 28.61, "longitude": 77.23}
        ]
    }
    with patch(REQUESTS_GET, return_value=make_mock_response(fake)):
        match = find_city("New Delhi")
    assert match.name == "New Delhi"
    assert match.country == "India"
    assert match.latitude == 28.61


def test_no_match_gives_helpful_message():
    # Open-Meteo leaves out "results" when nothing matches.
    with patch(REQUESTS_GET, return_value=make_mock_response({"generationtime_ms": 0.5})):
        with pytest.raises(GeocodingError, match="No city found"):
            find_city("Atlantisville")


def test_empty_name_is_rejected_without_a_network_call():
    with patch(REQUESTS_GET) as fake_get:
        with pytest.raises(GeocodingError, match="Please enter a city name"):
            find_city("   ")
    fake_get.assert_not_called()


def test_network_error_gives_friendly_message():
    with patch(REQUESTS_GET, side_effect=requests.ConnectionError("no internet")):
        with pytest.raises(GeocodingError, match="Could not look up"):
            find_city("Mumbai")