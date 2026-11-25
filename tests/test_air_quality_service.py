from datetime import datetime, timedelta
from unittest.mock import patch

import pytest

from app.dto.air_quality_dto import HourlyAirQuality
from app.services.air_quality_service import _average, get_dashboard
from app.services.open_meteo_service import OpenMeteoError

FETCH = "app.services.air_quality_service.fetch_hourly_air_quality"


def make_readings(count, pm2_5_for_hour=lambda hour: 60.0):
    """Make `count` hourly readings starting at midnight on 24 Nov 2026."""
    start = datetime(2026, 11, 24, 0, 0)
    readings = []
    for hour in range(count):
        readings.append(
            HourlyAirQuality(
                observed_at=start + timedelta(hours=hour),
                pm2_5=pm2_5_for_hour(hour),
                pm10=20.0,
                no2=20.0,
                o3=20.0,
                so2=10.0,
                co=500.0,  # µg/m³, which is 0.5 mg/m³
            )
        )
    return readings


def test_average_uses_only_the_last_hours():
    # pm2_5 equals the hour number, so hours 13 to 36 average to 24.5.
    readings = make_readings(48, pm2_5_for_hour=lambda hour: float(hour))
    assert _average(readings, 36, "pm2_5", 24) == pytest.approx(24.5)


def test_dashboard_picks_the_current_hour():
    readings = make_readings(48)
    with patch(FETCH, return_value=readings):
        dashboard = get_dashboard(28.6, 77.2, now=datetime(2026, 11, 25, 12, 30))
    assert dashboard.latest.observed_at == datetime(2026, 11, 25, 12, 0)
    assert len(dashboard.history) == 24


def test_dashboard_aqi_comes_from_the_averages():
    readings = make_readings(48)
    with patch(FETCH, return_value=readings):
        dashboard = get_dashboard(28.6, 77.2, now=datetime(2026, 11, 25, 12, 30))
    # PM2.5 at 60 gives a sub-index of 100, which is the worst pollutant here.
    assert dashboard.aqi == 100
    assert dashboard.category == "Satisfactory"
    assert dashboard.prominent_pollutant == "pm2_5"


def test_no_data_before_now_raises_friendly_error():
    readings = make_readings(48)
    with patch(FETCH, return_value=readings):
        with pytest.raises(OpenMeteoError, match="No air-quality data"):
            get_dashboard(28.6, 77.2, now=datetime(2026, 11, 23, 10, 0))