from datetime import datetime
from unittest.mock import patch

import pytest

from app import create_app
from app.dto.air_quality_dto import AirQualityDashboard, HourlyAirQuality
from app.services.open_meteo_service import OpenMeteoError


@pytest.fixture
def map_client():
    app = create_app(test_config={"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "TESTING": True})
    with app.test_client() as client:
        yield client


def sample_dashboard():
    hour = HourlyAirQuality(
        observed_at=datetime(2026, 11, 25, 12, 0),
        pm2_5=60.0, pm10=20.0, no2=20.0, o3=20.0, so2=10.0, co=500.0,
    )
    return AirQualityDashboard(
        latitude=28.61, longitude=77.23,
        observed_at=hour.observed_at, latest=hour,
        aqi=145, category="Moderate", prominent_pollutant="pm2_5",
        history=[hour],
    )


def test_map_page_renders_leaflet(map_client):
    resp = map_client.get("/map")
    assert resp.status_code == 200
    assert b"India AQI Heatmap" in resp.data
    assert b"leaflet" in resp.data.lower()


def test_api_aqi_map_data_returns_json_and_caches(map_client):
    with patch("app.controllers.map_controller.get_dashboard", return_value=sample_dashboard()) as mock_dash:
        resp1 = map_client.get("/api/aqi-map-data")
        resp2 = map_client.get("/api/aqi-map-data")

    assert resp1.status_code == 200
    data = resp1.get_json()
    assert isinstance(data, list)
    assert len(data) == 25
    assert {"city", "lat", "lon", "aqi", "category"}.issubset(data[0].keys())
    # Second request should hit the in-memory cache, so get_dashboard isn't called 50 times.
    assert mock_dash.call_count == 25
    assert resp2.get_json() == data


def test_api_aqi_map_data_handles_partial_failures(map_client):
    def sometimes_fail(lat, lon):
        if lat > 25:
            raise OpenMeteoError("timeout")
        return sample_dashboard()

    with patch("app.controllers.map_controller.get_dashboard", side_effect=sometimes_fail):
        resp = map_client.get("/api/aqi-map-data")

    assert resp.status_code == 200
    data = resp.get_json()
    assert 0 < len(data) < 25
