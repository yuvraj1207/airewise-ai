from datetime import datetime, timedelta

from app.dto.air_quality_dto import ForecastHour, HourlyAirQuality
from app.services.air_quality_service import build_forecast, plan_activity


def make_readings(count):
    """Make `count` hourly readings starting at midnight on 24 Nov 2026, all with the same values."""
    start = datetime(2026, 11, 24, 0, 0)
    return [
        HourlyAirQuality(
            observed_at=start + timedelta(hours=hour),
            pm2_5=60.0, pm10=20.0, no2=20.0, o3=20.0, so2=10.0, co=500.0,
        )
        for hour in range(count)
    ]


def test_forecast_starts_the_hour_after_now():
    readings = make_readings(48)
    forecast = build_forecast(readings, index=36)
    assert forecast[0].observed_at == datetime(2026, 11, 25, 13, 0)


def test_forecast_stops_at_the_end_of_the_data():
    readings = make_readings(48)
    forecast = build_forecast(readings, index=36)
    # Hours 37 to 47 exist, which makes 11 forecast hours.
    assert len(forecast) == 11


def test_forecast_respects_the_hour_limit():
    readings = make_readings(48)
    assert len(build_forecast(readings, index=10, hours=5)) == 5


def test_plan_activity_picks_best_and_worst_hours():
    base = datetime(2026, 11, 25)
    forecast = [
        ForecastHour(base + timedelta(hours=i), aqi, "test")
        for i, aqi in enumerate([120, 40, 200, 80, 300])
    ]
    best, worst = plan_activity(forecast)
    assert best[0].aqi == 40
    assert worst[0].aqi == 300
    assert len(best) == 3
    assert len(worst) == 3