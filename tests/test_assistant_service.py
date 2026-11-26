from datetime import datetime
from unittest.mock import patch

import pytest

from app.dto.air_quality_dto import AirQualityDashboard, ForecastHour, HourlyAirQuality
from app.services.assistant_service import (
    build_assistant_prompt,
    answer_question,
    validate_question,
)


def sample_dashboard(with_forecast=True):
    hour = HourlyAirQuality(
        observed_at=datetime(2026, 11, 25, 12, 0),
        pm2_5=60.0, pm10=20.0, no2=20.0, o3=20.0, so2=10.0, co=500.0,
    )
    best = [ForecastHour(datetime(2026, 11, 26, 6, 0), 45, "Good")] if with_forecast else []
    worst = [ForecastHour(datetime(2026, 11, 26, 18, 0), 210, "Poor")] if with_forecast else []
    return AirQualityDashboard(
        latitude=28.61, longitude=77.23,
        observed_at=hour.observed_at, latest=hour,
        aqi=100, category="Satisfactory", prominent_pollutant="pm2_5",
        history=[hour], best_hours=best, worst_hours=worst,
    )


def test_prompt_includes_the_data_and_the_question():
    prompt = build_assistant_prompt(sample_dashboard(), "Delhi, India", "Is it safe to run?")
    assert "Current AQI: 100 (Satisfactory)" in prompt
    assert "AQI 45" in prompt
    assert "Question: Is it safe to run?" in prompt


def test_prompt_handles_missing_forecast():
    prompt = build_assistant_prompt(sample_dashboard(with_forecast=False), "Delhi, India", "Hi")
    assert "not available" in prompt


def test_empty_question_is_rejected():
    with pytest.raises(ValueError, match="Please type a question"):
        validate_question("   ")


def test_long_question_is_rejected():
    with pytest.raises(ValueError, match="under 300 characters"):
        validate_question("a" * 301)


def test_answer_sends_the_prompt_to_gemini():
    with patch("app.services.assistant_service.ask_gemini", return_value="Yes, it is fine.") as fake:
        result = answer_question(sample_dashboard(), "Delhi, India", "  Is it safe to run?  ")
    assert result == "Yes, it is fine."
    sent_prompt = fake.call_args[0][0]
    assert sent_prompt.endswith("Question: Is it safe to run?")