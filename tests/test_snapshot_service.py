from datetime import datetime, timedelta
from unittest.mock import patch

from app.dto.air_quality_dto import AirQualityDashboard, HourlyAirQuality
from app.services.air_quality_service import get_dashboard
from app.services.snapshot_service import save_dashboard_snapshot


def make_hour(hour):
    return HourlyAirQuality(
        observed_at=datetime(2026, 11, 25, hour, 0),
        pm2_5=60.0, pm10=20.0, no2=20.0, o3=20.0, so2=10.0, co=500.0,
    )


def sample_dashboard():
    history = [make_hour(10), make_hour(11)]
    return AirQualityDashboard(
        latitude=28.61, longitude=77.23,
        observed_at=history[-1].observed_at, latest=history[-1],
        aqi=100, category="Satisfactory", prominent_pollutant="pm2_5",
        history=history, history_aqi=[100, None],
    )


def test_save_passes_location_and_hours_to_the_repositories():
    dashboard = sample_dashboard()
    with patch("app.services.snapshot_service.get_or_create_location", return_value="LOCATION") as get_location, \
         patch("app.services.snapshot_service.upsert_readings") as upsert, \
         patch("app.services.snapshot_service.db") as fake_db:
        save_dashboard_snapshot("Delhi", "India", dashboard)

    get_location.assert_called_once_with("Delhi", "India", 28.61, 77.23)
    location, hours, aqi_values = upsert.call_args[0][:3]
    assert location == "LOCATION"
    assert len(hours) == 2
    assert aqi_values == [100, None]
    fake_db.session.commit.assert_called_once()


def test_dashboard_fills_history_aqi_for_each_history_hour():
    # 48 hours of data, with "now" at the 37th hour, gives a full 24-hour history.
    start = datetime(2026, 11, 24, 0, 0)
    readings = [
        HourlyAirQuality(
            observed_at=start + timedelta(hours=h),
            pm2_5=60.0, pm10=20.0, no2=20.0, o3=20.0, so2=10.0, co=500.0,
        )
        for h in range(48)
    ]
    with patch("app.services.air_quality_service.fetch_hourly_air_quality", return_value=readings):
        dashboard = get_dashboard(28.6, 77.2, now=datetime(2026, 11, 25, 12, 30))
    assert len(dashboard.history) == 24
    assert len(dashboard.history_aqi) == 24
    assert all(value == 100 for value in dashboard.history_aqi)