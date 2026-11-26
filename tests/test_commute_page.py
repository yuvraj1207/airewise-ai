from datetime import datetime, timedelta
from unittest.mock import patch

import pytest

from app import create_app
from app.dto.air_quality_dto import AirQualityDashboard, ForecastHour, HourlyAirQuality
from app.dto.location_dto import LocationMatch

FIND_CITY = "app.controllers.air_quality_controller.find_city"
GET_DASHBOARD = "app.controllers.air_quality_controller.get_dashboard"
DELHI_MATCH = LocationMatch(name="Delhi", country="India", latitude=28.61, longitude=77.23)


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def dashboard_with_forecast(aqi_by_hour, default=150):
    """A dashboard whose next 24 hours have the AQI values given per hour."""
    hour = HourlyAirQuality(
        observed_at=datetime(2026, 11, 25, 12, 0),
        pm2_5=60.0, pm10=20.0, no2=20.0, o3=20.0, so2=10.0, co=500.0,
    )
    start = datetime(2026, 11, 26, 0, 0)
    forecast = [
        ForecastHour(start + timedelta(hours=h), aqi_by_hour.get(h, default), "Moderate")
        for h in range(24)
    ]
    return AirQualityDashboard(
        latitude=28.61, longitude=77.23,
        observed_at=hour.observed_at, latest=hour,
        aqi=100, category="Satisfactory", prominent_pollutant="pm2_5",
        history=[hour], forecast=forecast,
    )


def test_commute_plan_is_shown(client):
    with patch(FIND_CITY, return_value=DELHI_MATCH), \
         patch(GET_DASHBOARD, return_value=dashboard_with_forecast({8: 40})):
        response = client.get("/air-quality?city=Delhi")
    assert b"Morning commute" in response.data
    assert b"Cycling or walking" in response.data


def test_asthma_changes_the_commute_advice(client):
    # With no clean hours, the morning window uses moderate air, so asthma changes the advice.
    with patch(FIND_CITY, return_value=DELHI_MATCH), \
         patch(GET_DASHBOARD, return_value=dashboard_with_forecast({})):
        response = client.get("/air-quality?city=Delhi&asthma=on")
    assert b"Covered transport" in response.data
