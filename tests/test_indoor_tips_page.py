from datetime import datetime
from unittest.mock import patch

import pytest

from app import create_app
from app.dto.air_quality_dto import AirQualityDashboard, HourlyAirQuality
from app.dto.location_dto import LocationMatch
from app.services.gemini_service import GeminiError

FIND_CITY = "app.controllers.air_quality_controller.find_city"
DELHI_MATCH = LocationMatch(name="Delhi", country="India", latitude=28.61, longitude=77.23)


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


def test_standard_indoor_tips_show_when_gemini_fails(client):
    error = GeminiError("The AI recommendations are unavailable right now.")
    with patch(FIND_CITY, return_value=DELHI_MATCH), \
         patch("app.controllers.air_quality_controller.get_dashboard", return_value=sample_dashboard()), \
         patch("app.controllers.air_quality_controller.get_daily_recommendations", side_effect=error), \
         patch("app.controllers.air_quality_controller.get_indoor_tips", side_effect=error):
        response = client.get("/air-quality?city=Delhi")
    assert response.status_code == 200
    assert b"Personal indoor tips are unavailable" in response.data
    assert b"HEPA filter" in response.data


def test_gemini_indoor_tips_are_shown_when_they_work(client):
    with patch(FIND_CITY, return_value=DELHI_MATCH), \
         patch("app.controllers.air_quality_controller.get_dashboard", return_value=sample_dashboard()), \
         patch("app.controllers.air_quality_controller.get_daily_recommendations", return_value="ok"), \
         patch("app.controllers.air_quality_controller.get_indoor_tips", return_value="- Open windows at dawn."):
        response = client.get("/air-quality?city=Delhi")
    assert b"- Open windows at dawn." in response.data
    assert b"Personal indoor tips are unavailable" not in response.data
