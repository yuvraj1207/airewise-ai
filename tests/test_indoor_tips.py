from datetime import datetime
from unittest.mock import patch

from app.dto.air_quality_dto import AirQualityDashboard, ForecastHour, HourlyAirQuality
from app.services.indoor_tips_service import (
    build_indoor_prompt,
    get_indoor_tips,
    standard_indoor_tips,
)


def sample_dashboard(with_forecast=True):
    hour = HourlyAirQuality(
        observed_at=datetime(2026, 11, 25, 12, 0),
        pm2_5=60.0, pm10=20.0, no2=20.0, o3=20.0, so2=10.0, co=500.0,
    )
    best = [ForecastHour(datetime(2026, 11, 26, 6, 0), 45, "Good")] if with_forecast else []
    return AirQualityDashboard(
        latitude=28.61, longitude=77.23,
        observed_at=hour.observed_at, latest=hour,
        aqi=100, category="Satisfactory", prominent_pollutant="pm2_5",
        history=[hour], best_hours=best,
    )


def test_prompt_includes_aqi_and_best_hour():
    prompt = build_indoor_prompt(sample_dashboard(), "Delhi, India")
    assert "Current outdoor AQI: 100 (Satisfactory)" in prompt
    assert "AQI 45" in prompt


def test_prompt_handles_missing_forecast():
    prompt = build_indoor_prompt(sample_dashboard(with_forecast=False), "Delhi, India")
    assert "not available" in prompt


def test_get_indoor_tips_sends_the_place_to_gemini():
    with patch("app.services.indoor_tips_service.ask_gemini", return_value="- Open windows at dawn.") as fake:
        result = get_indoor_tips(sample_dashboard(), "Delhi, India")
    assert result == "- Open windows at dawn."
    assert "Delhi, India" in fake.call_args[0][0]


def test_standard_tips_put_the_best_hour_first():
    tips = standard_indoor_tips(sample_dashboard())
    assert "AQI 45" in tips[0]
    assert len(tips) == 5


def test_standard_tips_without_forecast_have_four():
    assert len(standard_indoor_tips(sample_dashboard(with_forecast=False))) == 4