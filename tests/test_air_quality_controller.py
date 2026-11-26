from datetime import datetime
from unittest.mock import patch

import pytest

from app import create_app
from app.dto.air_quality_dto import AirQualityDashboard, HourlyAirQuality
from app.dto.location_dto import LocationMatch
from app.services.open_meteo_service import OpenMeteoError


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def sample_dashboard():
    hour = HourlyAirQuality(
        observed_at=datetime(2026, 11, 25, 12, 0),
        pm2_5=60.0, pm10=20.0, no2=20.0, o3=20.0, so2=10.0, co=500.0,
    )
    return AirQualityDashboard(
        latitude=28.61, longitude=77.23,
        observed_at=hour.observed_at, latest=hour,
        aqi=100, category="Satisfactory", prominent_pollutant="pm2_5",
        history=[hour],
    )


def test_empty_form_shows_the_page(client):
    response = client.get("/air-quality")
    assert response.status_code == 200
    assert b"Check air quality" in response.data
    assert b'name="lat"' not in response.data
    assert b'name="lon"' not in response.data


def test_missing_city_shows_friendly_message(client):
    response = client.get("/air-quality?city=")
    assert response.status_code == 200
    assert b"Please enter a city name." in response.data


def test_city_search_shows_the_dashboard(client):
    match = LocationMatch(name="Delhi", country="India", latitude=28.61, longitude=77.23)
    with patch("app.controllers.air_quality_controller.find_city", return_value=match), \
         patch("app.controllers.air_quality_controller.get_dashboard", return_value=sample_dashboard()):
        response = client.get("/air-quality?city=Delhi")
    assert response.status_code == 200
    assert b"Delhi, India" in response.data
    assert b"AQI 100" in response.data
    assert b"View 7-day history for Delhi" in response.data


def test_service_error_shows_friendly_message_not_a_traceback(client):
    match = LocationMatch(name="Delhi", country="India", latitude=28.61, longitude=77.23)
    error = OpenMeteoError("Could not get air-quality data right now. Please try again.")
    with patch("app.controllers.air_quality_controller.find_city", return_value=match), \
         patch("app.controllers.air_quality_controller.get_dashboard", side_effect=error):
        response = client.get("/air-quality?city=Delhi")
    assert response.status_code == 200
    assert b"Could not get air-quality data" in response.data
    assert b"Traceback" not in response.data
